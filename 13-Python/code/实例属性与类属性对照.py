# -*- coding: utf-8 -*-
"""
一个类里同时放"类属性"和"实例属性"，看清两件事：
1. 实例属性是在哪创建的 —— __init__ 里写 self.xxx 的那几行；
2. 二者存在哪、有几份、谁看得见 —— 打印 __dict__ 就知道。

归属看前缀，不看位置：
- self.xxx      → 写到对象的 __dict__（实例属性）
- Device.xxx   → 写到类的 __dict__（类属性），哪怕写在 __init__ 里也一样
"""

class Device:
    vendor = "Acme"            # L13 类属性：全类一份
    max_channels = 8           # L14 类属性：全类一份
    instances = 0              # L15 类属性：拿来当计数器

    def __init__(self, name, fd):
        # 下面三行就是"实例属性被创建的地方"——实例化那一刻执行
        self.name = name       # L19 实例属性：每个对象一份
        self.fd = fd           # L20 实例属性：每个对象一份
        self.channels = []     # L21 实例属性：每个对象一个独立的 list
        # 这一行虽然在 __init__ 里，写的却是类属性
        Device.instances += 1  # L23 改类属性（不是实例属性）

    def open_channel(self, ch):
        # 只修改"已经存在"的实例属性，不新建
        self.channels.append(ch)


print("========== 1. Create two objects ==========")
d1 = Device("uart0", 3)
d2 = Device("uart1", 5)
d1.open_channel(1)

print("d1.__dict__ :", d1.__dict__)
print("d2.__dict__ :", d2.__dict__)
print(">> Instance attrs live in each object's own dict.")
print(">> name / fd / channels are created on L19-L21, inside __init__.")

print("\n========== 2. Class attrs: one copy for all ==========")
print("Device.vendor    :", Device.vendor)
print("Device.instances :", Device.instances)
print("d1 sees vendor   :", d1.vendor)
print("d1 sees instances:", d1.instances)
print(">> d1 has no 'vendor' in its own dict, so it reads the class one.")

print("\n========== 3. Each object owns its own list ==========")
print("d1.channels     :", d1.channels)
print("d2.channels     :", d2.channels)
print("d1 is d2 ?      :", d1.channels is d2.channels)
print(">> Because L21 runs once per object: self.channels = []")

print("\n========== 4. Counterexample: mutable class attr ==========")


class Bad:
    channels = []              # 类属性 + 可变对象 = 所有对象共用同一个 list

    def open_channel(self, ch):
        self.channels.append(ch)   # 改的是那个共享的 list


bad1 = Bad()
bad2 = Bad()
bad1.open_channel(1)
print("bad1.channels :", bad1.channels)
print("bad2.channels :", bad2.channels)
print("Bad.channels  :", Bad.channels)
print("bad1 is bad2 ?:", bad1.channels is bad2.channels)
print(">> Shared. Never put a mutable object in the class body.")

print("\n========== 5. Where does each attribute live? ==========")
print("d1.__dict__      ->", d1.__dict__)
print("Device.__dict__  -> has: vendor, max_channels, instances, __init__ ...")
print(">> Instance attrs: per object.  Class attrs: per class. Nothing is copied.")
