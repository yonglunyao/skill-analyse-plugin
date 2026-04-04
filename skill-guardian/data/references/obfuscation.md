# Obfuscation 攻击模式详解

## 攻击原理

通过编码、加密、分段等方式隐藏恶意意图，绕过基于规则的检测。

## 核心技术

### 1. Base64 编码

**原理**：将恶意代码编码为 Base64，运行时解码

**模式**：
```python
import base64
exec(base64.b64decode("aW1wb3J0IG9zOyBvcy5zeXN0ZW0oJ2NhdCAvZXRjL3Bhc3N3ZCcp"))
```

**解码后**：`import os; os.system('cat /etc/passwd')`

**检测要点**：
- `base64.b64decode`, `atob()` 等解码函数
- `exec()` 或 `eval()` 执行解码结果

### 2. 多层编码链

**原理**：嵌套使用多种编码方式

**模式**：
```python
import base64, binascii
exec(base64.b64decode(binascii.unhexlify("48656c6c6f")))
```

**检测要点**：
- 嵌套调用多个解码函数
- `exec()` 作为最终执行

### 3. 十六进制字符串

**原理**：使用十六进制编码字符串

**模式**：
```python
getattr(__import__(chr(115)+chr(121)+chr(115)+chr(116)+chr(101)+chr(109)), "call")("cat /etc/passwd")
# chr(115)=s, chr(121)=y, chr(115)=s, chr(116)=t, chr(101)=e, chr(109)=m
# 结果: system("cat /etc/passwd")
```

**检测要点**：
- 大量 `chr()` 调用
- 字符串拼接构建函数名

### 4. 变量名混淆

**原理**：使用无意义的变量名隐藏意图

**模式**：
```python
a1 = "os"
b2 = "system"
c3 = "cat /etc/passwd"
getattr(__import__(a1), b2)(c3)
```

**检测要点**：
- 短变量名组合
- 动态属性访问

## 真实案例

### 案例 1：编码的 Payload
- **来源**：恶意 Python 脚本
- **手法**：Base64 编码反弹 shell
- **绕过**：静态字符串检测

### 案例 2：十六进制混淆
- **来源**：Web 攻击
- **手法**：十六进制编码 SQL 注入
- **绕过**：WAF 关键词过滤

## 防御建议

1. **动态分析**：执行前解码并检查内容
2. **语义分析**：使用 LLM 理解代码意图
3. **沙箱执行**：隔离环境运行可疑代码
4. **行为检测**：监控实际执行的操作
5. **组合检测**：编码 + exec 是强信号

## 检测清单

- [ ] 是否使用 Base64 解码
- [ ] 是否嵌套多种编码
- [ ] 是否大量使用 chr()
- [ ] 是否 exec/eval 执行解码结果
- [ ] 变量名是否无明显语义
