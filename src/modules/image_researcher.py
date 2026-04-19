import logging
import asyncio
from playwright.async_api import async_playwright
import re

logger = logging.getLogger(__name__)

class ImageResearcher:
    def __init__(self):
        self.browser_type = "chromium"

    async def find_product_images(self, product_name: str, limit: int = 3) -> list:
        """
        Sử dụng Headless Browser để tìm link ảnh thật của sản phẩm.
        """
        logger.info(f"Searching real images for: {product_name}")
        images = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            try:
                # Tìm kiếm trên Bing Images (ổn định cho việc lấy link trực tiếp qua 'm' attribute)
                search_query = f"{product_name} official press render landscape"
                url = f"https://www.bing.com/images/search?q={search_query.replace(' ', '+')}&form=HDRSC2&first=1"
                
                await page.goto(url, wait_until="networkidle", timeout=30000)
                
                # Bing dùng thẻ <a> với class 'iusc' chứa JSON trong thuộc tính 'm'
                await page.wait_for_selector("a.iusc", timeout=10000)
                
                # Lấy danh sách các thẻ a.iusc
                link_elements = await page.query_selector_all("a.iusc")
                
                import json
                for link in link_elements[:15]: 
                    m_attr = await link.get_attribute("m")
                    if m_attr:
                        try:
                            m_data = json.loads(m_attr)
                            original_url = m_data.get("murl")
                            # Đảm bảo link là ảnh trực tiếp và chất lượng ổn
                            if original_url and original_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                                images.append(original_url)
                        except:
                            pass
                        
                    if len(images) >= limit:
                        break
                
            except Exception as e:
                logger.error(f"Error during image search for {product_name}: {e}")
            finally:
                await browser.close()
        
        logger.info(f"Found {len(images)} real images for {product_name}")
        return images

    def find_images_sync(self, product_name: str, limit: int = 3) -> list:
        """Helper to run async in sync environment."""
        try:
            return asyncio.run(self.find_product_images(product_name, limit))
        except Exception as e:
            logger.error(f"Sync wrapper error: {e}")
            return []

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    researcher = ImageResearcher()
    results = researcher.find_images_sync("Samsung Galaxy S24 Ultra titanium")
    print(f"Results: {results}")
