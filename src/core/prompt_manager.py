import os

class PromptManager:
    def __init__(self, rules_dir=".system/rules"):
        self.rules_dir = rules_dir

    def _read_file(self, filename):
        path = os.path.join(self.rules_dir, filename)
        if not os.path.exists(path):
            return ""
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()

    def get_content_rules(self) -> str:
        """Đọc file content_rules.md để lấy các quy tắc."""
        return self._read_file("content_rules.md")

    def get_system_instructions(self) -> str:
        """Nếu có các file instruction khác, có thể thêm vào đây."""
        return ""
