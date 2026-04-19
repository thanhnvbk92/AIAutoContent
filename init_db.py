from src.database.session import init_db, SessionLocal
from src.database.models import PromptTemplate

def seed_templates():
    db = SessionLocal()
    existing = db.query(PromptTemplate).first()
    if not existing:
        templates = [
            PromptTemplate(
                name="Case study (Phân tích thực tế)",
                description="Phân tích chuyên sâu về các dự án, sản phẩm hoặc chiến dịch công nghệ thực tế.",
                system_prompt="You are a professional business and tech analyst. Write detailed case studies including Background, Challenges, Solutions, and Results. Use Markdown and professional tone.",
                user_prompt_template="Write a comprehensive case study about: {topic}. Focus on real-world application, challenges faced, and lessons learned."
            ),
            PromptTemplate(
                name="Fix Lỗi (Bug & Technical Fixes)",
                description="Hướng dẫn sửa lỗi lập trình, lỗi hệ thống và các vấn đề kỹ thuật khác.",
                system_prompt="You are a senior developer. Write clear, step-by-step bug fixing guides. Include code snippets where applicable and explain why the error occurs.",
                user_prompt_template="Write a technical guide to fix this issue: {topic}. Include symptoms, root cause, and clear steps to resolve with code examples."
            ),
            PromptTemplate(
                name="Hướng dẫn (Tutorials)",
                description="Các bài viết hướng dẫn sử dụng công nghệ, phần mềm hoặc quy trình step-by-step.",
                system_prompt="You are a technical educator. Write easy-to-follow tutorials for developers and creators. Use clear steps, bold key terms, and summaries.",
                user_prompt_template="Create a step-by-step tutorial for: {topic}. Ensure the flow is logical and covers everything from setup to final result."
            ),
            PromptTemplate(
                name="So sánh & Kiếm tiền (Monetization)",
                description="So sánh công cụ, sản phẩm và chia sẻ các phương pháp tối ưu hóa thu nhập online.",
                system_prompt="You are an expert in digital marketing and monetization. Compare tools/services objectively and provide actionable tips for earning money online.",
                user_prompt_template="Write a comparison or monetization guide about: {topic}. Highlight the pros/cons and potential ROI for content creators."
            )
        ]
        db.add_all(templates)
        db.commit()
        print("Seeded default templates.")
    db.close()

if __name__ == "__main__":
    from src.database.models import Base
    from src.database.session import engine
    print("Dropping old tables to recreate DB with templates...")
    Base.metadata.drop_all(bind=engine)
    print("Initializing database...")
    init_db()
    seed_templates()
    print("Database initialized successfully!")

