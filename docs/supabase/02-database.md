# 数据库（Database）

RDS Supabase 基于 RDS PostgreSQL 提供标准 SQL 和自动生成的 Data API。应用可以通过 SDK 访问表或视图，不必为每张表编写一组增删改查接口。

## 使用 JavaScript 读写数据

先[开通项目并配置访问白名单](01-project-guide.md)，再按 [RDS Supabase SDK 使用指南](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-rds-supabase-sdks) 初始化 `supabase` 客户端。以下示例假设已创建 `instruments` 表，包含主键 `id` 和文本列 `name`；当前用户须具备相应的表权限，并满足行级安全（RLS）策略。写操作请在测试表上执行。

**查询**：`select()` 可从表或视图读取数据。SDK 在 `data` 中返回结果，在 `error` 中返回错误。

```javascript
const { data, error } = await supabase.from('instruments').select('id, name');
```

**插入**：`insert()` 新增一行。如果主键已存在，该操作会返回错误。

```javascript
const { error } = await supabase.from('instruments').insert({ id: 1, name: 'violin' });
```

**更新**：用过滤条件指定要修改的行。例如，仅修改 `id = 1` 的记录：

```javascript
const { error } = await supabase.from('instruments').update({ name: 'piano' }).eq('id', 1);
```

**更新或插入**：`upsert()` 在键值冲突时更新已有行，不冲突时插入新行。默认按主键判断；也可用 `onConflict` 指定具有唯一约束的列（复合键用逗号分隔）。链式调用 `.select()` 返回写入后的行。

```javascript
const { data, error } = await supabase.from('instruments')
  .upsert({ id: 1, name: 'piano' }).select();
```

例如，若另有 `users` 表且 `handle` 有唯一约束，可按 `handle` 匹配：

```javascript
const { data, error } = await supabase.from('users')
  .upsert({ handle: 'demo', display_name: 'Demo' }, { onConflict: 'handle' }).select();
```

**删除**：先确认过滤条件只匹配预期的记录，再调用 `delete()`。

```javascript
const { error } = await supabase.from('instruments').delete().eq('id', 1);
```

## 配置 PostgREST 自定义参数

`pgrst.db_schemas` 控制 Data API 可访问的 Schema 范围，`pgrst.db_max_rows` 限制单次请求最多返回的行数。修改前请检查当前配置，仅暴露确实需要的 Schema；这两项配置不能代替数据库权限或 RLS 策略。

1. 以 `postgres` 用户在 Dashboard 的 **SQL Editor** 中检查设置权限和当前配置：

    ```sql
    SELECT has_parameter_privilege('postgres', 'pgrst.db_schemas', 'SET') AS can_set_schemas,
           has_parameter_privilege('postgres', 'pgrst.db_max_rows', 'SET') AS can_set_max_rows;
    SELECT rolname, rolconfig FROM pg_roles WHERE rolname = 'authenticator';
    ```

2. 确认有权设置后，按业务需要设置 `authenticator` 角色的参数。下例把 `finance` 纳入可见范围，并将单次返回行数限制为 2；请替换成项目所需的**完整** Schema 清单和行数。

    ```sql
    ALTER ROLE authenticator SET pgrst.db_schemas = 'public,storage,graphql_public,finance';
    ALTER ROLE authenticator SET pgrst.db_max_rows = '2';
    ```

3. 通知 PostgREST 重新加载配置和 Schema，再查询角色配置核对结果。

    ```sql
    NOTIFY pgrst, 'reload config';
    NOTIFY pgrst, 'reload schema';
    SELECT rolname, rolconfig FROM pg_roles WHERE rolname = 'authenticator';
    ```

相关参考：[Supabase Database](https://supabase.com/docs/guides/database/overview)、[JavaScript 查询 API](https://supabase.com/docs/reference/javascript/select)、[Postgres 管理 REST API](https://supabase.github.io/postgres-meta/#/)。

来源：[阿里云帮助中心 · 数据库（Database）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/database)。
