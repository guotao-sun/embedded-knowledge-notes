# Python 可迭代对象、迭代器与 `__iter__()` 的调用关系

> 专题笔记：Iterable 与 Iterator 的区别、`iter()` / `next()` 与特殊方法 `__iter__()` / `__next__()` 的对应关系、for 循环的自动迭代过程，以及自定义类如何实现可迭代能力。

## 目录

- 01 可迭代对象和迭代器
- 02 for 会自动调用 `__iter__()` 和 `__next__()`
- 03 `iter()` 和 `__iter__()` 是什么关系？
- 04 自定义类如何实现可迭代能力？
- 05 为什么自定义类要这样写？
- 06 每种对象都可以提供自己的迭代器；迭代协议
- 07 最后总结

---

## 01 可迭代对象和迭代器

Python 中有两个容易混淆的概念：

- **可迭代对象（Iterable）**：实现了 `__iter__()` 方法，可以通过 `iter()` 获取迭代器。
- **迭代器（Iterator）**：实现了 `__iter__()` 和 `__next__()` 方法，可以通过 `next()` 逐个获取元素。

例如：

```python
prompts = [10, 20, 30]
```

`prompts` 是一个 list 对象，它是可迭代对象，但它本身不是迭代器。

可以通过 `iter()` 获取它的迭代器：

```python
iterator = iter(prompts)
```

然后通过 `next()` 获取元素：

```python
print(next(iterator))  # 10
print(next(iterator))  # 20
print(next(iterator))  # 30
```

继续调用 `next()`，会抛出 `StopIteration` 异常，表示迭代结束。

---

## 02 for 会自动调用 `__iter__()` 和 `__next__()`

例如：

```python
prompts = [10, 20, 30]
for item in prompts:
    print(item)
```

Python 会自动完成迭代过程。可以近似理解为：

```python
iterator = iter(prompts)
while True:
    try:
        item = next(iterator)
        print(item)
    except StopIteration:
        break
```

其中：

- `iter(prompts)` 会调用 `prompts.__iter__()`；
- `next(iterator)` 会调用 `iterator.__next__()`。

因此：

- for 自动完成获取迭代器和逐个取出元素的过程；
- `iter()` 负责获取迭代器；
- `next()` 负责从迭代器中获取下一个元素。

---

## 03 `iter()` 和 `__iter__()` 是什么关系？

`iter()` 是 Python 内置函数，`__iter__()` 是对象实现的特殊方法。

可以这样理解：

- `iter()` 是统一的调用入口；
- `__iter__()` 是对象提供迭代能力的具体实现。

例如：

```python
prompts = [10, 20, 30]
iterator = iter(prompts)
```

内部可以理解为：

```python
iterator = prompts.__iter__()
```

但实际编程时，通常使用 `iter(prompts)`，而不是直接调用 `prompts.__iter__()`，因为 `iter()` 是 Python 提供的统一接口。

---

## 04 自定义类如何实现可迭代能力？

看下面的代码：

```python
class MyLinkedList:
    def __init__(self, data):
        self.data = data

    def __iter__(self):
        return iter(self.data)

linked_list = MyLinkedList([10, 20, 30])
for item in linked_list:
    print(item)
```

输出：

```
10 20 30
```

这里有一个值得注意的地方：

```python
def __iter__(self):
    return iter(self.data)
```

为什么在 `__iter__()` 方法里面又调用了一次 `iter()`？因为这里实际上涉及两个不同的对象。

### 4.1 第一个对象：MyLinkedList 对象

```python
linked_list = MyLinkedList([10, 20, 30])
```

创建了一个 MyLinkedList 对象，它内部保存了一个 list：

```python
self.data = [10, 20, 30]
```

当执行：

```python
for item in linked_list:
```

Python 首先调用：

```python
linked_list.__iter__()
```

也就是我们自己定义的：

```python
def __iter__(self):
    return iter(self.data)
```

### 4.2 第二个对象：内部的 list 对象

进入 `__iter__()` 后，执行：

```python
iter(self.data)
```

注意，此时 `self.data` 是一个 list 对象。因此，`iter()` 会调用这个 list 对象自己的：

```python
self.data.__iter__()
```

最终返回一个 list_iterator 对象，这个迭代器负责逐个提供 list 中的元素。

### 4.3 完整调用流程

整个过程可以理解为：

```
执行 for item in linked_list
               |
               v
     iter(linked_list)
               |
               v
     linked_list.__iter__()
               |
               v
     return iter(self.data)
               |
               v
        iter(self.data)
               |
               v
       self.data.__iter__()
               |
               v
       返回 list_iterator
               |
               v
        反复调用 next()
               |
               v
       iterator.__next__()
               |
               v
       10 -> 20 -> 30
```

这里实际上调用了两次 `__iter__()`，但针对的是不同对象：

- 第一次：调用 `linked_list.__iter__()`，由我们自己定义；
- 第二次：调用 `self.data.__iter__()`，由 Python 内置 list 类型提供。

所以并不是重复调用同一个对象的 `__iter__()`。

---

## 05 为什么自定义类要这样写？

因为这个 MyLinkedList 类只是包装了一个 Python list：

```python
self.data = data
```

我们并没有自己实现逐个获取元素的逻辑。因此，可以直接借用 Python list 已经实现好的迭代能力：

```python
def __iter__(self):
    return iter(self.data)
```

这相当于告诉 Python：当有人想遍历我的 MyLinkedList 对象时，就把内部 data 的迭代器交给他。这样，我们自己的类就具备了可迭代能力。

---

## 06 每种对象都可以提供自己的迭代器；迭代协议

> 注意：并不是所有数据结构的 `iter()` 最终都会落到 list、dict、tuple、set 这几种内置容器的迭代器上。更准确地说：**每种可迭代对象都可以提供自己的迭代器实现。**

### 6.1 内置数据结构各自有独立迭代器

```python
a = [1, 2, 3]
b = {'a': 1, 'b': 2}
c = (10, 20, 30)
d = {100, 200, 300}

print(type(iter(a)))   # list_iterator
print(type(iter(b)))  # dict_keyiterator
print(type(iter(c)))  # tuple_iterator
print(type(iter(d)))   # set_iterator
```

它们分别有自己的迭代器实现，**并不是都转换成 `list_iterator`**。

### 6.2 自定义类的两种实现方式

**方式一：委托给内部对象**（就是第 04 节的写法），把内部 list 的迭代器交出去：

```python
class MyData:
    def __init__(self):
        self.data = [10, 20, 30]

    def __iter__(self):
        return iter(self.data)
```

调用链：

```
iter(obj)
   │
   v
MyData.__iter__()
   │
   v
iter(self.data)
   │
   v
list.__iter__()
   │
   v
list_iterator
```

这种情况下，逐层调用最终到达 list 迭代器才成立。

**方式二：自己实现迭代器**（同时写 `__iter__` 和 `__next__`），就不再调用 `list.__iter__()` 来创建迭代器：

```python
class MyData:
    def __init__(self):
        self.index = 0
        self.data = [10, 20, 30]

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.data):
            raise StopIteration
        value = self.data[self.index]
        self.index += 1
        return value
```

- `__iter__()` 返回 `self`：自己这个对象就是迭代器；
- `__next__()` 自己维护下标，逐个返回元素；取完后抛出 `StopIteration`。

### 6.3 迭代协议：不要求继承统一基类

Python 并不要求所有数据结构必须继承某个统一的迭代器基类，它规定的是一套**协议**：

| 方法 | 作用 |
|---|---|
| `__iter__()` | 返回一个迭代器 |
| `__next__()` | 返回下一个元素，没有元素时抛出 `StopIteration` |

只要对象遵守这套协议，就可以参与 Python 的迭代机制。

---

## 07 最后总结

| 操作 | 作用 |
|---|---|
| `iter(obj)` | 获取对象的迭代器，调用对象的 `__iter__()` |
| `obj.__iter__()` | 对象提供迭代器的具体实现 |
| `next(iterator)` | 获取迭代器的下一个元素 |
| `iterator.__next__()` | 迭代器提供下一个元素的具体实现 |
| `for item in obj` | 自动获取迭代器，并不断获取下一个元素，直到迭代结束 |

记住两个核心关系：

- `iter()` 是统一入口，`__iter__()` 是对象提供的协议实现；
- for 自动完成 `iter()` 和 `next()` 的整个过程，而 `next()` 只负责从已经存在的迭代器中获取下一个元素。

Python 的迭代协议让不同的数据结构都可以使用统一的 for 语法进行遍历，而不需要关心它们内部具体是如何存储数据的。
