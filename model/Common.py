"""
デバッグ用とかですべてのクラスに共通化してつけたいメソッドとかを書く
"""

class Common:
    def __init__(self):
        self.print_log = True

        if self.print_generated_log:
            self.print_generated_log()

    def print_generated_log(self):
        print(f"{self.__class__.__name__} object is generated.")
