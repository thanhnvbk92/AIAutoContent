import time
import threading
import logging

logger = logging.getLogger(__name__)

class GlobalRateLimiter:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if not cls._instance:
                cls._instance = super(GlobalRateLimiter, cls).__new__(cls)
                # Mặc định chờ 6 giây giữa các request (đảm bảo ~10 RPM cho model Free)
                cls._instance.min_interval = 6.0 
                cls._instance.last_request_time = 0
        return cls._instance

    def wait(self):
        """Đảm bảo khoảng cách thời gian tối thiểu giữa các lần gọi."""
        with self._lock:
            current_time = time.time()
            elapsed = current_time - self.last_request_time
            
            if elapsed < self.min_interval:
                wait_time = self.min_interval - elapsed
                logger.info(f"Rate Limiter: Waiting {wait_time:.2f}s to respect API limits...")
                time.sleep(wait_time)
            
            self.last_request_time = time.time()

rate_limiter = GlobalRateLimiter()
