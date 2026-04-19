from src.database.manager import DatabaseManager

def seed_viral_topics():
    db = DatabaseManager()
    
    # Mapping of Category Index to Topics
    categorized_topics = {
        1: [ # SEO Guide
            "Tối ưu hóa AEO (Answer Engine Optimization) năm 2026",
            "AI vs SEO truyền thống: Đâu là chìa khóa thành công?",
            "Xây dựng Topical Authority bằng AI cho website mới",
            "Đánh giá các công cụ AI SEO tốt nhất 2026",
            "Tối ưu hóa nội dung cho tìm kiếm ưu tiên AI",
            "Cách theo dõi hiển thị thương hiệu trong kết quả AI",
            "SEO dự đoán: Tìm kiếm trend trước khi nó bùng nổ",
            "Vận hành nội dung quy mô lớn bằng Agent AI",
            "Tương lai của nghiên cứu từ khóa trong kỷ nguyên AI",
            "E-E-A-T và độ tin cậy của nội dung do AI viết"
        ],
        2: [ # Product Review
            "Đánh giá Robot hút bụi thông minh thế hệ 2026",
            "Top 5 thiết bị du lịch đa năng cho mùa hè 2026",
            "Quiet Luxury Tech: Khi đồ công nghệ là tác phẩm nghệ thuật",
            "Đánh giá đồng hồ theo dõi sức khỏe và căng thẳng AI",
            "Kính thông minh Smart Glasses 2.0: Có đáng để đầu tư?",
            "Laptop 'Pro' giá rẻ: Hiệu năng đỉnh cao cho sinh viên",
            "Sức hút của điện thoại 'Dumb Phone' trong thế giới số",
            "Công cụ làm vườn thông minh điều khiển bằng cảm biến",
            "Xu hướng nước hoa mùi thực phẩm (Gourmand) 2026",
            "Thời trang bền vững: Đánh giá các chất liệu hữu cơ mới"
        ],
        3: [ # Listicle / Top 10
            "Top 10 công nghệ bước ra từ phòng thí nghiệm năm 2026",
            "10 đột phá của Physical AI thay đổi cuộc sống hàng ngày",
            "10 giải pháp năng lượng mới thay thế pin lithium",
            "10 nền tảng AI-Native thay đổi cách viết phần mềm",
            "Top 10 cột mốc đáng nhớ của kinh tế vũ trụ 2026",
            "10 phát minh y khoa đột phá giúp kéo dài tuổi thọ",
            "Top 10 công nghệ định hình lại ngành vận tải 2026",
            "10 giải pháp an ninh mạng chống lại AI tấn công",
            "10 công nghệ viễn tưởng nay đã trở thành hiện thực",
            "Top 10 đột phá hạ tầng thông minh cho đô thị"
        ],
        4: [ # News / Trending (Mapped to default or news template)
            "Hệ thống đa tác vụ Multiagent Systems bùng nổ",
            "Thương mại Agent: AI tự động đàm phán và mua sắm",
            "Sự lên ngôi của các mô hình ngôn ngữ chuyên sâu cho ngành",
            "Confidential Computing: Bảo mật dữ liệu trong kỷ nguyên AI",
            "An ninh mạng chủ động: Dự đoán đòn tấn công trước khi xảy ra",
            "Máy tính lượng tử: Từ thử nghiệm đến ứng dụng thực tế",
            "Siêu máy tính AI: Cuộc đua hạ tầng toàn cầu 2026",
            "Giải pháp công nghệ bền vững cho trung tâm dữ liệu",
            "Tích hợp Physical AI vào thiết bị công nghiệp",
            "Phát triển phần mềm AI-Native: Tương lai của Code"
        ]
    }

    print("Seeding viral topics...")
    for template_id, topics in categorized_topics.items():
        for topic_name in topics:
            try:
                db.create_topic(
                    keyword=topic_name,
                    description=f"Viral Research Seed 2026",
                    template_id=template_id
                )
                print(f"Added: {topic_name}")
            except Exception as e:
                print(f"Skipped (likely duplicate): {topic_name}")

if __name__ == "__main__":
    seed_viral_topics()
