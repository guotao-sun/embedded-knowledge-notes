# -*- coding: utf-8 -*-
"""
怎么判断类里的方法要不要 self？

按顺序问三个问题：
1. 要用"这个对象自己的数据"、或者要改对象的状态吗？
   → 实例方法，第一个参数写 self
2. 不需要对象，但需要"类本身"（没对象时也要造对象、读类级配置）？
   → 类方法，@classmethod + cls
3. 对象和类都不需要，纯靠参数算？
   → 静态方法，@staticmethod（也可以干脆写成模块级函数）

本文件同时纠正两个常见误解，都用真实运行结果说话：
- 误解一："用了类属性就必须 classmethod"
  实际上实例方法用 self.game 一样能读，这是最常见的写法。
- 误解二："类里不能有裸函数"
  语法上允许。裸函数通过类名调用能跑，只有通过实例调用才报错。
  所以"必须加装饰器"是规范建议，不是语言强制。
"""

# ============================================================
# 一个类里放四种方法，对照着看
# ============================================================
class Player:
    game = "RPG"                       # 类属性：所有玩家共用

    def __init__(self, name, hp):
        self.name = name               # 实例属性：每个玩家自己的
        self.hp = hp

    # ① 实例方法：用 self.name / self.hp，动的是这个对象
    def attack(self):
        self.hp += 10
        print(f"{self.name} attacks! HP now {self.hp}")

    # ② 实例方法读类属性：self.game 沿 实例 → 类 → 父类 查找
    #    这就是"读类级配置"最常用的写法，不需要 classmethod
    def game_name(self):
        return self.game

    # ③ 类方法：真正的用途是"没有现成对象，也要造一个"（工厂 / 替代构造函数）
    #    这里 cls 指向 Player，子类调用时指向子类，所以造出来的是子类实例
    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["hp"])

    # ④ 静态方法：谁的数据都不碰，输入输出全靠参数
    @staticmethod
    def is_valid_hp(hp):
        return hp >= 0


print("========== Four methods in one class ==========")
p1 = Player("Alice", 100)
p1.attack()                                        # 实例方法：self = p1
print("Class attr via instance method:", p1.game_name())
print("Class attr via class name:", Player.game)
p2 = Player.from_dict({"name": "Bob", "hp": 80})   # 类方法：cls = Player
print("Built by classmethod:", p2.name, p2.hp)
print("HP valid?", Player.is_valid_hp(-5))         # 静态方法：谁都不进

# ============================================================
# 误解一：读类属性不一定非要 classmethod
# ============================================================
print("\n========== Misunderstanding 1: class attr and self ==========")


class Room:
    kind = "classroom"

    def kind_via_self(self):        # 实例方法读类属性
        return self.kind

    def kind_via_type(self):        # 跟随实际类型，子类里取到子类的值
        return type(self).kind


r = Room()
print("self.kind:", r.kind_via_self())
print("type(self).kind:", r.kind_via_type())
print("Room.kind:", Room.kind)
print(">> Reading a class attr works in all three forms.")
print(">> classmethod is needed only when there is NO object at all.")

# ============================================================
# 误解二：裸函数不是语法错误，只是调用方式不同
# ============================================================
print("\n========== Misunderstanding 2: a bare function in a class ==========")


class Wrong:
    def hello():                     # 没 self，也没装饰器
        print("I am a bare function in a class")


print("--- Call via class (works) ---")
Wrong.hello()

print("--- Call via instance (crashes) ---")
try:
    w = Wrong()
    w.hello()
except TypeError as e:
    print("Error type:", type(e).__name__)
    print("Error message:", e)
    print(">> Reason: Python auto-passes the object as the first argument,")
    print("   but hello() has no slot for it.")

print(">> So it is not forbidden by the language.")
print("   It is only a bad habit: the same function behaves differently,")
print("   depending on how you call it.")

# ============================================================
# 判断流程（按顺序问）
# ============================================================
print("\n========== How to decide (3 questions) ==========")
print("Q1: Does the body use this object's own data (self.xxx, self.x = ...)?")
print("    YES -> instance method, first param self")
print("Q2: No object needed, but you need the CLASS itself")
print("    (build an object without one, or read class-level config)?")
print("    YES -> classmethod, @classmethod, first param cls")
print("Q3: Neither object nor class, pure calculation from arguments?")
print("    -> staticmethod, @staticmethod, no self")
print("")
print("Note 1: an instance method can also read class attrs via self.game.")
print("Note 2: a bare function is legal. It only fails when called via an instance,")
print("        so the convention is: write self, or add a decorator.")
