// config.js - 用户配置后端地址
const DEFAULT_CONFIG = {
    // 用户在这里填写自己的后端地址
    serverUrl: localStorage.getItem('agent_server_url') || '',
    token: localStorage.getItem('agent_token') || ''
};

// 导出配置
window.APP_CONFIG = DEFAULT_CONFIG;
