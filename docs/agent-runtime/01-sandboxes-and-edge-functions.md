# 使用沙箱和边缘函数

RDS Supabase提供沙箱和边缘函数能力。沙箱基于e2b SDK，为您提供安全隔离的代码执行环境；边缘函数基于Deno运行时，支持在Supabase实例中部署和运行服务端TypeScript函数。本文介绍如何启用并使用沙箱和边缘函数。

## **前提条件**
* 已创建RDS Supabase实例，且实例处于**运行中**状态。

* 实例所在地域为华北2（北京）、华东2（上海）、华东1（杭州）、华南1（深圳）或西南1（成都）。

* 已完成关联角色[AliyunServiceRoleForRDSAISupabase](https://help.aliyun.com/document_detail/461722.html)授权。

## 计费说明
沙箱和边缘函数功能目前处于**公测阶段**，暂不收费。

## 启用沙箱和边缘函数
1. 登录[RDS控制台](https://rdsnext.console.aliyun.com)，在左侧导航栏单击**AI应用开发Supabase**。

2. 在上方选择地域后,单击目标实例的ID,进入实例的**基本信息**页面。

3. 在左侧导航栏中，单击**沙箱和边缘函数**。

4. 打开**启用沙箱和边缘函数**开关。

    开启后，页面将显示可用的沙箱模板列表。

## 使用沙箱
沙箱基于e2b SDK提供安全隔离的代码执行环境，支持文件操作、命令执行和代码运行。使用沙箱前，您需要完成域名绑定和SDK环境配置。

### 步骤一：绑定域名

为Supabase实例的IP地址绑定域名。在开发测试场景中，您可以将域名绑定到本地`/etc/hosts`文件中。

1. 在实例详情页中获取实例的外网连接地址对应的IP地址。

2. 在本地`/etc/hosts`文件中添加域名映射记录。本文以`<实例ID>.sb.rds.com` 为示例域名：

    ```bash
    <实例IP地址> <实例ID>.sb.rds.com
    ```

### 步骤二：下载e2b SDK的patch代码

从GitHub[下载e2b SDK](https://github.com/aliyun-rds-pg/e2b-sdk-patch)的patch代码，用于适配RDS Supabase的路由方式。

### 步骤三：（可选）配置SSL实现HTTPS访问

如需通过HTTPS访问沙箱，请先为Supabase实例配置SSL证书。具体操作，请参见[RDS Supabase配置SSL实现HTTPS访问](https://help.aliyun.com/document_detail/3021993.html)。

配置SSL后，设置以下环境变量：

```bash
# rootCA.pem为生成Supabase实例SSL证书对应的CA证书
export SSL_CERT_FILE="/xxx/rootCA.pem"
export REQUESTS_CA_BUNDLE="/xxx/rootCA.pem"
```

### 步骤四：配置e2b SDK环境变量

设置以下环境变量，用于e2b SDK连接Supabase实例。

```bash
# E2B_DOMAIN：步骤一绑定的域名
export E2B_DOMAIN="<实例ID>.sb.rds.com"

# E2B_API_KEY：Supabase实例的Service Key
export E2B_API_KEY="<your_service_key>"
```


**说明**

获取Service Key：在实例详情页右上角，单击**获取API Key** ，在弹出的对话框中复制**ServiceKey**的值。

### 步骤五：获取模板ID并创建沙箱

1. 在实例详情页的**沙箱和边缘函数** 页面中，查看**沙箱模板** 表格，复制目标模板的**模板ID**。

2. 在您的项目代码中引入步骤二下载的patch文件，使用模板ID创建沙箱。

以下提供Python和TypeScript两种语言的示例代码。

## Python
使用Python的e2b SDK创建沙箱并执行操作。

```python
import time
from e2b_code_interpreter import Sandbox
from patch_e2b import patch_e2b

# 启用HTTPS（如未配置SSL，请改为False）
patch_e2b(True)

# 使用控制台中获取的模板ID创建沙箱
sbx: Sandbox = Sandbox.create(
    template="<模板ID>",
    timeout=600,
    request_timeout=300
)
print("sandbox_id: " + sbx.sandbox_id)

try:
    # 写入文件
    sbx.files.write("/home/user/test.txt", "Hello from sandbox!")

    # 读取文件
    content = sbx.files.read("/home/user/test.txt")
    print(f"File content: {content}")

    # 执行Shell命令
    result = sbx.commands.run("ls -la /home/user")
    print(f"Exit code: {result.exit_code}")
    print(f"Stdout: {result.stdout}")

    # 执行Python代码
    time.sleep(1)
    execution = sbx.run_code("print('hello world')")
    print(f"Results: {execution.results}")
    print(f"Logs: {execution.logs}")
finally:
    sbx.kill()
    print("Sandbox closed.")
```

## TypeScript
使用TypeScript的e2b SDK创建沙箱并执行操作。

```typescript
import { patchE2b } from './patchE2b'
import { Sandbox } from '@e2b/code-interpreter'

// 启用HTTPS（如未配置SSL，请改为false）
await patchE2b(true)

// 使用控制台中获取的模板ID创建沙箱
const sandbox = await Sandbox.create('<模板ID>', {
  timeoutMs: 600_000,
  requestTimeoutMs: 300_000,
})
console.log(`sandbox_id: ${sandbox.sandboxId}`)

try {
  // 写入文件
  await sandbox.files.write('/home/user/test.txt', 'Hello from sandbox!')

  // 读取文件
  const content = await sandbox.files.read('/home/user/test.txt')
  console.log(`File content: ${content}`)

  // 执行Shell命令
  const result = await sandbox.commands.run('ls -la /home/user')
  console.log(`Exit code: ${result.exitCode}`)
  console.log(`Stdout: ${result.stdout}`)

  // 执行Python代码
  await new Promise(r => setTimeout(r, 1000))
  const execution = await sandbox.runCode("print('hello world')")
  console.log(`Results: ${JSON.stringify(execution.results)}`)
  console.log(`Logs: ${JSON.stringify(execution.logs)}`)
} finally {
  await sandbox.kill()
  console.log('Sandbox closed.')
}
```

## 使用边缘函数
边缘函数基于Deno运行时，支持在Supabase实例中部署和运行服务端TypeScript函数。通过Agent Runtime控制台，您可以创建、部署、管理边缘函数以及配置Secret。

### 访问Agent Runtime控制台

在浏览器中访问以下地址进入Agent Runtime控制台：

```bash
http://<Supabase实例外网连接地址>/agent-runtime
```


**说明**

外网连接地址可在实例详情页的**网络信息**区域获取。

### 部署边缘函数


**说明**

每个Supabase实例最多可创建**5**个边缘函数。

1. 在Agent Runtime控制台的左侧导航栏中，单击**Functions**。

2. 单击右上角的**Deploy a new function**。

3. 在**Create new edge function**页面中，编写函数代码。

    以下是一个简单的边缘函数示例：

    ```typescript
    import "jsr:@supabase/functions-js/edge-runtime.d.ts";

    interface reqPayload {
      name: string;
    }

    Deno.serve(async (req: Request) => {
      const { name }: reqPayload = await req.json();
      const data = {
        message: `Hello ${name}!`,
      };
      return new Response(
        JSON.stringify(data),
        { headers: { 'Content-Type': 'application/json' } }
      );
    });
    ```

4. 在页面底部的**Function name** 中输入函数名称，然后单击**Deploy Function**完成部署。

### 管理边缘函数

在Functions列表中，单击目标函数名称进入函数详情页。在该页面中，您可以执行以下操作：

* **查看和编辑代码** ：在**Code** 标签页中查看函数代码，修改后单击**Deploy updates**部署更新。

* **配置函数设置** ：在**Settings** 标签页中，修改函数名称或启用/禁用JWT验证（**VERIFY JWT**开关）。

* **删除函数** ：在**Settings** 标签页底部的**Danger Zone** 区域，单击**Delete Function**删除函数。


    **警告**

    删除操作不可恢复，请谨慎操作。

### 管理Secret

Secret用于在边缘函数中安全地存储和使用敏感信息（如API密钥、数据库连接字符串等）。

1. 在Agent Runtime控制台的左侧导航栏中，单击**Secrets**。

2. 单击右上角的**Add new secret**。

3. 输入Secret的名称和值，完成创建。


**说明**

系统默认创建以下Secret供边缘函数使用：`SUPABASE_URL`、`SUPABASE_ANON_KEY`、`SUPABASE_SERVICE_ROLE_KEY`、`SUPABASE_DB_URL`和`SUPABASE_PUBLIC_URL`。您可以直接在边缘函数代码中通过`Deno.env.get('SECRET_NAME')`获取这些值。

来源：[阿里云帮助中心 · 使用沙箱和边缘函数](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/using-sandboxes-and-edge-functions)。
