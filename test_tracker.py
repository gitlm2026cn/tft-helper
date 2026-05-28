import sys
sys.path.insert(0, '.')
from tracker.card_tracker import CardTracker

print("正在测试卡牌跟踪器...")
tracker = CardTracker()

# 模拟记录一些卡牌
print("记录卡牌: 辛吉德")
tracker.record("辛吉德")
print("记录卡牌: 卡蜜尔")
tracker.record("卡蜜尔")
print("记录卡牌: 辛吉德")
tracker.record("辛吉德")
print("记录卡牌: 盖伦")
tracker.record("盖伦")

# 显示卡池统计
summary = tracker.cost_summary()
print("\n卡池统计:")
for cost, data in summary.items():
    print(f"  {cost}费:")
    print(f"    总卡牌: {data['total_pool']}")
    print(f"    已记录: {data['seen']}")
    print(f"    剩余: {data['remaining']}")

# 显示详细记录
print("\n详细记录:")
for name, count in tracker.seen.items():
    if count > 0:
        print(f"  {name}: {count} 次")

print("\n卡牌跟踪器测试成功！")
