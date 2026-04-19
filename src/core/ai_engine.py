import os
import logging
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from src.core.prompt_manager import PromptManager
from src.database.manager import DatabaseManager
from src.utils.rate_limiter import rate_limiter
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

load_dotenv()
logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self):
        self.db = DatabaseManager()
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.base_url = os.getenv("OPENROUTER_BASE_URL")
        self.prompt_manager = PromptManager()
        self.preferred_model = None # Ghi nhớ model đang chạy tốt
        
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is not set in .env file")

    def _get_llm(self, model_name: str):
        """Khởi tạo một instance ChatOpenAI mới theo model chỉ định."""
        return ChatOpenAI(
            openai_api_key=self.api_key,
            openai_api_base=self.base_url,
            model_name=model_name,
            temperature=0.7,
            max_retries=0 # Tự xử lý retry bằng tenacity
        )

    def _get_model_pool(self):
        """Lấy danh sách model từ database."""
        pool_str = self.db.get_setting("ai_model_pool", "")
        if not pool_str:
            # Fallback nếu DB trống
            return [os.getenv("AI_MODEL_NAME", "google/gemma-2-9b-it:free")]
        
        models = [m.strip() for m in pool_str.split(",") if m.strip()]
        
        # Đưa model đang chạy tốt (preferred_model) lên đầu nếu có
        if self.preferred_model in models:
            models.remove(self.preferred_model)
            models.insert(0, self.preferred_model)
            
        return models

    def _safe_invoke(self, messages):
        """Hàm bọc invoke với cơ chế Đa Model Failover và Rate Limiting."""
        models = self._get_model_pool()
        last_exception = None

        for model in models:
            logger.info(f"Using model: {model}")
            llm = self._get_llm(model)
            
            # Thêm retry cho từng model trước khi bỏ cuộc sang model khác
            @retry(
                stop=stop_after_attempt(2),
                wait=wait_exponential(multiplier=2, min=5, max=20),
                before_sleep=before_sleep_log(logger, logging.WARNING),
                reraise=True
            )
            def _attempt_invoke():
                rate_limiter.wait()
                return llm.invoke(messages)

            try:
                result = _attempt_invoke()
                self.preferred_model = model # Lưu model hoạt động tốt
                return result
            except Exception as e:
                last_exception = e
                # Nếu là lỗi Rate Limit (429) hoặc lỗi quota, chuyển sang model tiếp theo
                if "429" in str(e) or "quota" in str(e).lower() or "limit" in str(e).lower():
                    logger.warning(f"Model {model} hit limit. Error: {e}. Trying next model...")
                    continue
                else:
                    # Nếu lỗi khác (ví dụ: Prompt quá dài), báo lỗi luôn thay vì phí model tiếp theo
                    raise e
                    
        # Nếu duyệt hết pool vẫn lỗi
        logger.error("All models in pool failed or hit limits.")
        raise last_exception

    def classify_trend(self, title: str, description: str, templates: list) -> dict:
        """
        Dựa vào tiêu đề và mô tả của tin tức, phân loại nó vào một Template phù hợp.
        """
        template_options = "\n".join([f"- ID: {t.id} | Name: {t.name} | Description: {t.description}" for t in templates])
        
        system_prompt = f"""
        You are an AI Strategist. Your task is to analyze a news item and decide if it's worth writing an article about.
        If it's worth it, classify it into one of the provided Prompt Templates.
        
        Available Templates:
        {template_options}
        
        Rules:
        1. If the news is just noise (ads, trivial updates, duplicate), return 'low_quality'.
        2. If it fits a template, return the Template ID.
        3. If it's a good topic but doesn't fit any template perfectly, return 'no_match'.
        
        Output EXCLUSIVELY in JSON format:
        {{
            "decision": "high_quality" | "low_quality",
            "template_id": integer | null,
            "reason": "short explanation",
            "suggested_topic": "refined topic name in Vietnamese"
        }}
        """
        
        user_prompt = f"News Title: {title}\nDescription: {description}"
        
        try:
            response = self._safe_invoke([
                ("system", system_prompt),
                ("user", user_prompt)
            ])
            
            import json
            import re
            
            # Extract JSON from response (sometimes AI adds markdown blocks)
            content = response.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                return {"decision": "low_quality", "reason": "AI returned invalid format"}
                
        except Exception as e:
            return {"decision": "low_quality", "error": str(e)}

    def generate_content(self, topic: str, template: dict = None, available_images: list = None) -> dict:
        """
        Nhận vào một chủ đề và trả về nội dung đã được format.
        """
        # 1. Lấy các quy tắc từ PromptManager
        rules = self.prompt_manager.get_content_rules()
        
        # Thêm hướng dẫn về ảnh thật nếu có
        image_instruction = ""
        if available_images and len(available_images) > 0:
            image_list_str = "\n".join([f"- {url}" for url in available_images])
            image_instruction = f"""
            CRITICAL: Use these REAL PRODUCT IMAGES for this article. DO NOT use generic pollination AI links if these are available:
            {image_list_str}
            
            You MUST include at least these images in the body.
            """

        # 2. Xây dựng Prompt
        if template:
            system_prompt = f"""
            {template['system_prompt']}
            
            Follow these base rules strictly:
            {rules}
            
            {image_instruction}
            
            CRITICAL IMAGE RULE:
            If no real images were provided above, you MUST include at least 2 relevant landscape images using this format:
            ![Image Description](https://image.pollinations.ai/prompt/{{english_url_encoded_prompt}}?width=800&height=400&nologo=true)
            
            Output format:
            Title: [Your catchy, SEO-friendly title here]
            Content: [Your comprehensive article body here]
            """
            user_prompt = template['user_prompt_template'].replace("{topic}", topic)
        else:
            system_prompt = f"""
            You are an expert content creator. 
            Follow these rules strictly:
            {rules}
            
            {image_instruction}
 
            CRITICAL IMAGE RULE:
            If no real images were provided above, you MUST include at least 2 relevant landscape images using this format:
            ![Image Description](https://image.pollinations.ai/prompt/{{english_url_encoded_prompt}}?width=800&height=400&nologo=true)
            
            Output format:
            Title: [Your catchy, SEO-friendly title here]
            Content: [Your comprehensive article body here]
            """
            user_prompt = f"Write a comprehensive, engaging, and SEO-optimized article about the following topic: {topic}. Use Markdown formatting."

        # 3. Gọi AI
        try:
            response = self._safe_invoke([
                ("system", system_prompt),
                ("user", user_prompt)
            ])
            
            content_text = response.content
            
            # Tách tiêu đề và nội dung
            title = topic.capitalize()
            body = content_text
            
            if "Title:" in content_text and "Content:" in content_text:
                parts = content_text.split("Content:", 1)
                title_part = parts[0].replace("Title:", "").strip()
                body = parts[1].strip()
                title = title_part
            
            return {
                "title": title,
                "body": body,
                "success": True
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
