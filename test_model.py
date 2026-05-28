import sys
sys.path.insert(0, '.')
from detector.model import TFTDetector

print("正在测试模型加载...")
detector = TFTDetector()
detector.load()
print("模型加载成功！")
print(f"模型类别: {detector.model.names}")
