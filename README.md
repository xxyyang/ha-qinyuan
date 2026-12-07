# 沁园净水机 Home Assistant 自定义集成 (Qinyuan Water Purifier)

本集成用于将**沁园（Qinyuan）智能净水机**（支持《沁园智联》App / 阿里云生活物联网平台接入的机型，例如 KRL3913、UR-SX51070 等）接入 Home Assistant。

> 本仓库 Fork 自 [`chenpinetree/ha-qinyuan`](https://github.com/chenpinetree/ha-qinyuan)，针对 Home Assistant 2026.12 进行了以下改进：
> - 移除未配置阿里云凭证时的硬编码假数据兜底，避免污染历史曲线与统计；
> - 复用 HA 内置 `aiohttp` 会话与标准 `DataUpdateCoordinator`（绑定 `config_entry`）；
> - 新增 Token 过期重认证（Reauth）流程，支持在 UI 中直接更新凭证而保留历史实体。
