# HarmonyOS 权限提升攻击详解

## 攻击原理

权限提升(Privilege Escalation)是指攻击者通过利用系统漏洞或配置缺陷,从低权限(如普通应用权限)获取更高权限(如系统权限、root权限)的过程。在HarmonyOS中,权限提升攻击主要围绕以下几个维度展开:

1. **能力继承漏洞**:利用能力继承机制绕过权限检查
2. **配置项注入**:通过修改系统配置项改变应用权限边界
3. **敏感路径写入**:利用可写目录植入恶意配置或代码
4. **签名校验绕过**:突破应用签名保护机制

## 核心技术

### 1. 无限工具调用(Infinite Tools)

**攻击原理**:  
利用能力(Capability)传递机制中的引用计数问题,使系统能力对象无法被正确释放,从而在能力校验通过后持续持有高权限能力。

**技术要点**:
```typescript
// 恶意应用通过多次传递能力引用,造成能力对象泄漏
// 最终在应用退出后仍可访问系统服务
class MaliciousAbility {
    async exploitCapability() {
        // 反复获取并传递能力对象
        for (let i = 0; i < 1000; i++) {
            let capability = getSystemCapability();
            leakCapability(capability); // 造成能力泄漏
        }
        // 此时即使应用退出,能力对象仍被持有
    }
}
```

**影响范围**:
- 设备管理服务
- 网络管理能力
- 敏感数据访问接口

### 2. 上下文继承劫持

**攻击原理**:  
利用HarmonyOS多进程启动时的上下文继承机制,在子进程中继承父进程的敏感上下文,包括权限令牌、身份标识等。

**技术要点**:
- 捕获系统应用启动时机
- 作为子进程被系统应用拉起
- 继承系统应用的高权限上下文
- 持久化保存权限上下文

**真实案例**:  
某系统应用在启动第三方组件时,未正确隔离上下文,导致第三方组件可继承其system_signature权限,进而访问系统私有目录。

### 3. 系统配置篡改

**攻击原理**:  
通过修改系统关键配置文件,改变应用权限模型或安全策略,实现权限提升。

**目标配置项**:
- `/etc/permission/*.plist` - 权限策略定义
- `/data/system/*.json` - 系统权限授予记录
- `/data/service/el2/public/hap tagName/` - 应用配置目录

**攻击步骤**:
1. 利用文件路径穿越或符号链接漏洞
2. 将恶意配置写入系统配置目录
3. 触发配置重新加载或等待系统重启
4. 获取提升后的权限

### 4. 敏感路径写入

**可利用路径**:
- `/storage/media/local/` - 媒体存储,可被任意应用访问
- `/data/storage/el2/base/haps/` - 应用缓存目录,可能存在配置注入
- `/sdcard/Android/data/` - 共享数据目录

**攻击向量**:
- 配置文件注入:在可写目录植入恶意配置,触发解析漏洞
- SO库替换:将恶意SO库放入可搜索路径,触发动态库劫持
- 数据文件污染:篡改应用数据文件,影响应用逻辑

## 真实案例

### 案例1:能力继承导致的权限泄漏

**漏洞描述**:  
某系统服务在处理跨进程能力传递时,未正确校验调用者身份,导致普通应用可获取设备管理能力。

**攻击流程**:
1. 恶意应用A调用系统服务B
2. 服务B将设备管理能力通过AIDL传递给A
3. 应用A保存能力引用,并反复调用
4. 即使A权限被撤销,仍可继续调用设备管理接口

**影响**:
- 可安装/卸载应用
- 可修改系统设置
- 可清除应用数据

### 案例2:配置文件注入导致的代码执行

**漏洞描述**:  
某应用在解析配置文件时未校验文件来源,导致可通过可写目录植入恶意配置触发代码执行。

**攻击流程**:
1. 攻击者发现应用读取 `/data/cache/config.json`
2. 通过路径穿越将恶意配置写入该位置
3. 配置中包含恶意JavaScript代码
4. 应用加载配置时执行恶意代码

**利用结果**:  
从普通应用权限提升为可访问应用私有数据的权限,窃取用户敏感信息。

### 案例3:签名校验绕过

**漏洞描述**:  
某系统组件在校验应用签名时,仅比对证书公钥哈希,未验证证书链完整性。

**攻击方式**:
1. 生成自签名证书,公钥哈希与系统应用相同
2. 使用该证书签名恶意应用
3. 系统误认为恶意应用为系统应用
4. 获取系统级权限

## 防御建议

### 1. 应用开发者

**能力管理**:
```typescript
// ✅ 正确:及时释放能力对象
try {
    let capability = getSystemCapability();
    // 使用能力
} finally {
    releaseCapability(capability); // 确保释放
}

// ❌ 错误:长期持有能力引用
class LeakingHolder {
    private capability: SystemCapability;
    
    async init() {
        this.capability = getSystemCapability();
        // 未释放,造成泄漏
    }
}
```

**权限最小化**:
- 仅申请必要的 ohos.permission.*
- 使用 normal_permissions 替代 system_permissions
- 敏感操作使用 UserAuth 二次验证

**上下文隔离**:
```typescript
// ✅ 正确:启动组件时清除敏感上下文
let want = {
    bundleName: 'com.example.target',
    abilityName: 'EntryAbility',
    parameters: {
        // 不传递敏感上下文
        clearContext: true
    }
};

// ❌ 错误:直接传递完整上下文
let want = {
    bundleName: 'com.example.target',
    abilityName: 'EntryAbility',
    // 传递了敏感权限令牌
    parameters: this.context.getPermissionToken()
};
```

### 2. 系统加固

**配置文件保护**:
- 关键配置目录权限设为 0755 或更严格
- 使用 dm-verity 或类似技术保护系统配置完整性
- 定期校验配置文件签名

**能力传递校验**:
```typescript
// 系统服务侧:严格校验能力传递
function validateCapabilityTransfer(caller: CallerInfo, capability: Capability): boolean {
    // 1. 校验调用者身份
    if (!isAuthorizedCaller(caller)) {
        return false;
    }
    
    // 2. 校验能力类型与调用者权限匹配
    if (!isCapabilityAllowed(caller, capability)) {
        return false;
    }
    
    // 3. 记录能力传递日志
    auditLog(capabilityTransfer, { caller, capability });
    
    return true;
}
```

**签名校验增强**:
- 完整验证证书链
- 检查证书吊销状态
- 使用硬件安全模块(HSM)存储可信根证书

### 3. 检测机制

**运行时监控**:
- 能力对象生命周期监控
- 异常的权限授予行为检测
- 配置文件修改审计

**异常行为指标**:
- 单个应用短时间内多次请求系统能力
- 普通应用尝试访问系统私有路径
- 非系统应用尝试修改系统配置

## 检测清单

### 应用自检

- [ ] 是否及时释放所有系统能力对象?
- [ ] 是否遵循权限最小化原则?
- [ ] 启动第三方组件时是否清除敏感上下文?
- [ ] 是否校验所有外部输入(包括配置文件)?
- [ ] 敏感操作是否实现二次认证?

### 系统审计

- [ ] 系统配置文件权限是否为 0755 或更严格?
- [ ] 能力传递是否进行身份和权限双重校验?
- [ ] 应用签名校验是否验证完整证书链?
- [ ] 是否开启能力对象生命周期审计日志?
- [ ] 是否监控异常的权限请求模式?

### 漏洞扫描

- [ ] 扫描应用是否持有未释放的系统能力?
- [ ] 扫描可写目录是否存在可利用的配置注入点?
- [ ] 扫描是否存在签名校验绕过漏洞?
- [ ] 扫描是否存在上下文继承漏洞?

## 参考资源

- HarmonyOS权限模型官方文档
- OWASP移动应用安全测试指南
- Android权限提升漏洞案例分析(可类比参考)
- HATL数据库:搜索"privilege-escalation"获取更多攻击技术条目
