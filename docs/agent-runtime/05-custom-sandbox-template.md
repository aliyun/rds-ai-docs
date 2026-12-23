# 为 RDS Supabase 的 Agent Runtime 服务创建自定义沙箱模板

自定义沙箱模板可为RDS Supabase的agent-runtime服务提供包含特定软件、依赖项和启动逻辑的运行环境。本文介绍如何构建沙箱镜像、上传至容器镜像服务ACR企业版、创建自定义模板，并使用模板创建和验证沙箱。

## 前提条件
* 已创建RDS Supabase实例，且实例处于运行中状态，并已记录实例ID和地域。

* 已安装Docker，且本地或构建环境可以执行docker build、docker run和docker push。

* 已开通阿里云容器镜像服务ACR，并具备管理企业版实例、命名空间、镜像仓库和访问控制的权限。

* 已准备OpenAPI Explorer、阿里云CLI或阿里云SDK，用于调用OpenAPI。

* 已在RDS Supabase实例的"沙箱和边缘函数"页面启用沙箱功能。具体操作，请参见[使用沙箱和边缘函数](01-sandboxes-and-edge-functions.md)。

如果使用RAM用户或RAM角色，请为调用身份授予业务所需的最小权限。本文涉及以下API操作：

* `rdsai:DescribeAppInstanceAttribute`

* `rdsai:CreateSandboxTemplate`

* `vpc:DescribeVSwitchAttributes`


**说明**

ACR企业版实例、镜像存储、网络和沙箱运行可能产生费用。完成测试后，请及时清理不再使用的资源。

## 使用限制
创建自定义沙箱模板前，请确认环境满足以下要求。

* ACR企业版实例、RDS Supabase实例、VPC和交换机必须位于同一地域。

* 沙箱运行环境通过VPC内网拉取镜像，创建模板时须使用ACR控制台提供的VPC内网镜像地址。

* 用于配置ACR VPC访问的交换机至少有一个可用IP地址。

* 容器启动后的第一个进程（PID 1）必须是常驻进程，否则容器会在启动后立即退出。

## 操作流程
依次构建镜像、准备ACR资源、配置镜像访问、推送镜像并创建模板，最后验证沙箱运行情况。

### 步骤一：构建并验证镜像

先构建并在本地验证镜像，确保容器启动后保持运行。

1. 编写Dockerfile

    您可以通过BASE_IMAGE参数指定基础镜像：

    ```dockerfile
    ARG BASE_IMAGE
    FROM ${BASE_IMAGE}

    # 在此安装沙箱所需的软件，并复制必要文件。
    ```

    沙箱容器启动后的第一个进程（PID 1）必须是常驻进程，否则容器会在启动后立即退出。按以下优先级选择启动方式。
    方式一：沿用基础镜像的启动命令
    如果基础镜像已经配置可持续运行的ENTRYPOINT或CMD，不要覆盖该配置。

    ```dockerfile
    ARG BASE_IMAGE
    FROM ${BASE_IMAGE}

    # 添加自定义内容，但保留基础镜像原有的常驻启动命令。
    ```

    方式二：使用业务服务作为常驻进程
    如果镜像包含长期运行的业务服务，请让该服务以前台模式运行，并通过exec成为PID 1。

    ```dockerfile
    ARG BASE_IMAGE
    FROM ${BASE_IMAGE}

    COPY entrypoint.sh /usr/local/bin/entrypoint.sh
    RUN chmod +x /usr/local/bin/entrypoint.sh

    ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
    ```

    entrypoint.sh示例：

    ```shell
    #!/bin/sh
    set -e

    # 在此执行初始化逻辑。

    exec <业务服务的前台启动命令>
    ```

    使用exec可以使业务进程正确接收容器停止信号。
    方式三：使用兜底常驻命令
    仅当基础镜像没有常驻进程，且镜像中没有需要持续运行的业务服务时，使用以下兜底命令：

    ```dockerfile
    ARG BASE_IMAGE
    FROM ${BASE_IMAGE}

    ENTRYPOINT ["sleep"]
    CMD ["infinity"]
    ```


    **重要**

    使用该命令前，确认基础镜像包含sleep命令并支持sleep infinity。
2. 构建镜像

    构建命令中的镜像标签使用以下占位符，请按实际版本替换。

    | 变量 | 示例 | 说明 |
    | --- | --- | --- |
    | `<image-tag>` | `v1.0.0` | 镜像版本标签 |


    ```bash
    docker build \
      --build-arg BASE_IMAGE=<基础镜像地址> \
      -t custom-sandbox:<image-tag> \
      -f Dockerfile .
    ```

    以下示例使用Deno基础镜像：

    ```bash
    docker build \
      --build-arg BASE_IMAGE=denoland/deno:2.7.4 \
      -t custom-sandbox:v1.0.0 \
      -f Dockerfile .
    ```


    **说明**

    构建业务镜像时，遵循以下版本与安全要求：
    * 使用明确且不可变的镜像标签，例如v1.0.0，不要仅依赖latest。

    * 不要在镜像中保存密钥、访问令牌、数据库密码或个人信息。

    * 使用最小化基础镜像、非root用户和最小权限，并在发布前完成漏洞扫描。

3. 本地验证镜像

    启动测试容器：

    ```bash
    docker run -d --name custom-sandbox-test custom-sandbox:<image-tag>
    ```

    等待几秒，然后检查容器状态和启动命令：

    ```bash
    docker inspect \
      --format 'status={{.State.Status}} running={{.State.Running}} pid={{.State.Pid}} path={{.Path}} args={{json .Args}}' \
      custom-sandbox-test
    ```

    输出需要满足以下条件：
    * status为running。

    * running为true。

    * pid为非零值。

    * path和args与预期的常驻进程一致。

    检查容器进程及启动参数：

    ```bash
    docker top custom-sandbox-test -eo pid,ppid,comm,args
    ```

    在容器中执行测试命令：

    ```bash
    docker exec custom-sandbox-test sh -c 'echo sandbox-ok'
    ```

    预期输出：

    ```text
    sandbox-ok
    ```

    停止测试容器：

    ```bash
    docker stop custom-sandbox-test
    ```

    如果PID 1是业务服务，确认服务在Docker默认停止超时内退出。

### 步骤二：创建ACR企业版实例

创建用于存储自定义沙箱镜像的ACR企业版实例。已有与RDS Supabase实例同地域且符合要求的ACR企业版实例时，可直接复用。

在ACR控制台完成以下操作：

1. 选择与RDS Supabase实例相同的地域。

2. 根据镜像数量、存储容量、网络和高可用需求选择实例规格。

3. 按控制台提示完成OSS、VPC和云监控等资源授权。

4. 等待实例状态变为运行中。

有关创建方法，请参见[创建企业版实例](https://help.aliyun.com/document_detail/142168.html)。

### 步骤三：创建命名空间和镜像仓库

在步骤二准备的ACR企业版实例中创建命名空间和镜像仓库。已有符合要求的命名空间或仓库时，可复用对应资源。

| 变量 | 示例 | 说明 |
| --- | --- | --- |
| `<acr-namespace>` | `sandbox` | ACR命名空间 |
| `<acr-repository>` | `agent-runtime` | ACR镜像仓库 |


1. 创建命名空间，例如sandbox。

2. 在命名空间下创建镜像仓库，例如agent-runtime。

3. 根据实际安全要求设置仓库的公开或私有属性。

4. 记录控制台显示的登录地址、推送地址和拉取地址。


**说明**

不同ACR实例类型的命名空间配额和默认配置可能不同。以当前企业版实例控制台显示的信息为准。

有关命名空间的更多信息，请参见[使用企业版实例推送和拉取镜像](https://help.aliyun.com/document_detail/198690.html)。

### 步骤四：配置镜像拉取权限

如果agent-runtime拉取镜像时无法提供ACR登录凭证，请配置公开匿名拉取。

1. 将用于存储沙箱镜像的仓库设置为公有仓库。

2. 在ACR企业版实例的概览页面开启公开匿名拉取。


**警告**

公开匿名拉取意味着能够访问镜像地址的主体可能无需身份认证即可下载公有镜像。不要在镜像中保存密钥、令牌、数据库密码或个人信息。

* 如果必须启用公开匿名拉取，请使用独立ACR实例、命名空间或仓库隔离沙箱镜像。

有关镜像访问方式的更多信息，请参见[使用企业版实例推送和拉取镜像](https://help.aliyun.com/document_detail/198690.html)。

### 步骤五：配置ACR的VPC访问

将ACR企业版实例连接到RDS Supabase所在的VPC，使沙箱运行环境能够通过VPC内网访问镜像仓库。

1. 查询RDS Supabase实例的VSwitch ID


    | 变量 | 示例 | 说明 |
    | --- | --- | --- |
    | `<region-id>` | `cn-hangzhou` | RDS Supabase实例所在地域 |
    | `<instance-name>` | `ra-supabase-example` | RDS Supabase实例ID |


    调用DescribeAppInstanceAttribute，并传入RegionId和InstanceName。

    从响应中记录RDS Supabase实例使用的VSwitch ID。

    接口说明请参见[DescribeAppInstanceAttribute](https://help.aliyun.com/document_detail/3004524.html)。
2. 根据VSwitch ID查询VPC ID

    调用DescribeVSwitchAttributes，将上一步获得的VSwitch ID作为请求参数，并从响应中记录VPC ID。

    接口说明请参见[查询指定交换机的配置信息](https://help.aliyun.com/document_detail/448776.html)。
3. 在ACR中绑定VPC和交换机

    1. 进入ACR企业版实例的专有网络访问配置页面。

    2. 选择查询到的VPC。

    3. 选择同地域且具有可用IP地址的交换机。

    4. 创建VPC访问链路。

    5. 等待链路状态变为已生效。


    **重要**

    ACR企业版实例、RDS Supabase实例、VPC和VSwitch必须位于同一地域。创建访问链路会占用所选交换机中的一个IP地址。

    **警告**

    不要修改或删除ACR自动创建的PrivateZone Zone，否则可能导致VPC内域名解析失败。

    有关配置方法，请参见[配置专有网络的访问控制](https://help.aliyun.com/document_detail/142199.html)。

### 步骤六：推送镜像并获取VPC内网地址

使用ACR控制台提供的登录地址和推送地址上传镜像，然后获取并验证供沙箱拉取的VPC内网镜像地址。

1. 登录ACR

    使用ACR控制台显示的登录地址和访问凭证执行以下命令：

    ```bash
    docker login --username=<用户名> <ACR登录地址>
    ```


    **警告**

    不要将密码直接写入脚本、Dockerfile或命令历史。自动化环境应使用受控的凭据管理方式。
2. 标记并推送镜像

    ```bash
    docker tag \
      custom-sandbox:<image-tag> \
      <ACR推送地址>/<acr-namespace>/<acr-repository>:<image-tag>

    docker push \
      <ACR推送地址>/<acr-namespace>/<acr-repository>:<image-tag>
    ```

    推送完成后，检查以下结果：
    * 在ACR的镜像版本页面确认目标标签和镜像摘要存在。

3. 记录VPC内网镜像地址

    从ACR控制台复制该仓库的VPC内网镜像地址，并在下一步的Image参数中使用该地址。

    ```text
    <实例名称>-registry-vpc.<region-id>.cr.aliyuncs.com/<acr-namespace>/<acr-repository>:<image-tag>
    ```


    **重要**

    以上地址仅表示常见格式。请使用ACR控制台实际显示的VPC内网地址，不要手工猜测实例域名。

推送镜像并获取内网地址后，验证镜像地址和VPC访问链路：

* 确认复制的镜像地址包含目标命名空间、仓库和镜像标签，且为控制台显示的VPC内网地址。

* 确认ACR专有网络访问链路状态为已生效。

* 在同一VPC且具备容器运行环境的测试节点上，使用本步骤记录的VPC内网地址拉取镜像，确认能够拉取成功。

### 步骤七：调用API创建沙箱模板

调用RDS AI OpenAPI CreateSandboxTemplate创建自定义沙箱模板。

1. 配置请求参数

    请求示例中的模板名称使用以下占位符，请替换为实际名称。

    | 变量 | 示例 | 说明 |
    | --- | --- | --- |
    | `<template-name>` | `agent-runtime-custom-v1` | 沙箱模板名称 |


    根据实际环境配置以下参数：

    | 参数 | 本场景是否填写 | 说明 |
    | --- | --- | --- |
    | `InstanceName` | 是 | RDS Supabase实例ID。 |
    | `TemplateName` | 是 | 沙箱模板名称。 |
    | `RegionId` | 是 | RDS Supabase实例所在地域。 |
    | `Description` | 否 | 模板说明。API文档要求该值在VPC内唯一。 |
    | `DefaultCpu` | 否 | 默认CPU个数。API文档给出的取值范围为1～4。 |
    | `DefaultMemory` | 否 | 默认内存。API文档给出的取值范围为1 GiB～8 GiB。 |
    | `Replicas` | 否 | 预热沙箱数。API文档给出的取值范围为1～1,000。 |
    | `Image` | 是 | 步骤六获得并验证的ACR VPC内网镜像地址。 |
    | `Tags` | 否 | 模板标签。结构以当前API或SDK定义为准。 |


    请求参数示例：

    ```json
    {
      "RegionId": "<region-id>",
      "InstanceName": "<instance-name>",
      "TemplateName": "<template-name>",
      "Description": "agent-runtime-sandbox-v1",
      "Image": "<ACR VPC内网镜像地址>",
      "DefaultCpu": "2",
      "DefaultMemory": "4Gi",
      "Replicas": 1
    }
    ```


    **说明**

    通过OpenAPI Explorer、阿里云CLI或SDK调用时，以当前接口定义生成的参数格式为准。
2. 检查接口响应

    请求成功后，记录以下信息。其中RequestId可用于问题排查。
    * 保存CreateSandboxTemplate返回的RequestId和InstanceName。


    **重要**

    CreateSandboxTemplate的成功响应不包含模板ID、任务ID或模板运行状态。收到成功响应后，继续执行[步骤八：验证模板](#section-0000000000124)，不要仅根据HTTP状态码判断镜像能够正常运行。

    接口说明请参见[CreateSandboxTemplate](https://help.aliyun.com/document_detail/3048659.html)。

### 步骤八：验证模板 {#section-0000000000124}

创建模板后，按以下步骤配置访问环境、获取模板ID并创建测试沙箱。验证沙箱可运行后，再用于业务。

1. 完成域名绑定、SDK patch及环境变量配置；如需HTTPS访问，配置SSL。具体操作，请参见[使用沙箱和边缘函数](01-sandboxes-and-edge-functions.md)。

2. 在RDS Supabase实例的"沙箱和边缘函数"页面查询新模板，确认模板名称和配置符合预期，并复制模板ID。

3. 使用新模板的模板ID创建测试沙箱，确认容器保持运行，并执行镜像支持的简单命令，检查输出是否符合预期。自定义镜像不一定包含Code Interpreter所需的服务，请根据镜像实际提供的能力选择验证方式。

4. 停止测试沙箱，确认PID 1能够正确接收停止信号，且容器在预期时间内退出。

有关使用模板创建沙箱的方法，请参见[使用沙箱和边缘函数](01-sandboxes-and-edge-functions.md)。

**重要**

先在测试环境完成全流程验证，再将自定义模板用于生产业务。

## 后续操作
模板验证通过后，按以下要求记录版本信息、更新模板并清理不再使用的镜像。

* 记录模板名称、镜像标签、镜像摘要和API RequestId。

* 为新版本使用新的镜像标签和模板名称，并在验证完成前保留上一版本。

* 删除旧镜像前，确认没有模板、运行中沙箱或待创建沙箱依赖该镜像。

## 常见问题
下表列出了创建和使用自定义沙箱模板时可能遇到的问题。

| 现象或错误 | 可能原因 | 处理方法 |
| --- | --- | --- |
| `InvalidVSwitchId.NotFound` | VSwitch ID错误，或查询地域不一致。 | 确认RegionId、VSwitch ID和RDS Supabase实例地域一致。 |
| `IncorrectInstanceState` | RDS Supabase实例当前状态不支持操作。 | 等待实例进入可用状态，并确认实例未处于变配或维护状态。 |
| `InvalidParameter` | 参数格式、范围或组合不符合接口要求。 | 对照当前API文档检查CPU、内存、副本数、模板名称和镜像地址。 |
| `UserNotFound` | 调用身份不存在或授权不完整。 | 检查调用身份，并授予所需的RDS AI和VPC权限。 |
| 镜像已推送，但沙箱拉取失败。 | 使用了公网地址、VPC链路未生效、PrivateZone被修改，或仓库访问策略不匹配。 | 使用控制台显示的VPC内网地址，并检查VPC绑定、域名解析和仓库访问策略。 |
| 容器启动后立即退出。 | PID 1不是常驻进程，或启动脚本执行失败。 | 在本地运行镜像，并检查docker inspect、docker logs和docker top的结果。 |
| 镜像在开发环境可运行，但在沙箱中失败。 | CPU架构、系统依赖、文件权限或环境变量不一致。 | 明确构建目标架构，减少隐式依赖，并在接近生产环境的环境中测试。 |


## 相关文档
* [使用沙箱和边缘函数](01-sandboxes-and-edge-functions.md)

* [CreateSandboxTemplate](https://help.aliyun.com/document_detail/3048659.html)

* [DescribeAppInstanceAttribute](https://help.aliyun.com/document_detail/3004524.html)

* [DescribeVSwitchAttributes](https://help.aliyun.com/document_detail/448776.html)

* [创建企业版实例](https://help.aliyun.com/document_detail/142168.html)

* [使用企业版实例推送和拉取镜像](https://help.aliyun.com/document_detail/198690.html)

* [命名空间的基本操作](https://help.aliyun.com/document_detail/60765.html)

* [配置专有网络的访问控制](https://help.aliyun.com/document_detail/142199.html)

来源：[阿里云帮助中心 · 为 RDS Supabase 的 Agent Runtime 服务创建自定义沙箱模板](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/create-a-custom-sandbox-template-for-rds-supabase-agent-runtime-service)。
