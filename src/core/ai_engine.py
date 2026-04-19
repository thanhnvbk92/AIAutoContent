import os
import logging
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from src.core.prompt_manager import PromptManager
from src.utils.rate_limiter import rate_limiter
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

load_dotenv()
logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.base_url = os.getenv("OPENROUTER_BASE_URL")
        self.model_name = os.getenv("AI_MODEL_NAME")
        
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is not set in .env file")

        # OpenRouter uses OpenAI compatible API
        # Tắt max_retries mặc định để tự điều tiết bằng tenacity
        self.llm = ChatOpenAI(
            openai_api_key=self.api_key,
            openai_api_base=self.base_url,
            model_name=self.model_name,
            temperature=0.7,
            max_retries=0 
        )
        self.prompt_manager = PromptManager()

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=10, max=60),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    def _safe_invoke(self, messages):
        """Hàm bọc invoke với cơ chế Rate Limiting và Retry chuyên nghiệp."""
        rate_limiter.wait()
        return self.llm.invoke(messages)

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
