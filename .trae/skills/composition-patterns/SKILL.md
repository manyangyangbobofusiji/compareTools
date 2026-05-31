---
name: composition-patterns
description: 用于探索和实施 React/Vue 组件组合模式。适用于学习高阶组件、Render Props、Hooks 组合、Vue Composition API 等现代组件设计技术。
---

### 组件组合模式技能

这个技能用于深入学习和应用 React 和 Vue 框架中的组件组合模式，包括：

- 高阶组件（HOC）
- Render Props 模式
- Hooks 组合和自定义 Hooks
- Vue Composition API 和组合式函数
- 跨框架的组件设计模式
- 逻辑复用和关注点分离
- 组件模式最佳实践

### React 组合模式

**1. 高阶组件（HOC）**
- 一个函数，接收组件并返回增强后的新组件
- 用于横切关注点（cross-cutting concerns）
- 模式：`enhanceComponent = (WrappedComponent) => EnhancedComponent`
- 常见应用：权限检查、数据获取、日志记录

**2. Render Props**
- 一个接收 React 元素的函数 prop
- 模式：`<DataFetcher render={(data) => <Content data={data} />} />`
- 优点：灵活复用逻辑，避免嵌套 HOC
- 适用场景：需要共享状态和行为的组件

**3. Hooks 组合模式**
- 自定义 Hooks 提取和复用逻辑
- 模式：`useCustomLogic = (params) => { /* logic */ return { state, handlers } }`
- 组合多个 Hooks 构建复杂功能
- 最佳实践：单一职责，避免过度抽象

**4. Context + Hooks 组合**
- 使用 Context 提供依赖注入
- 组合多个 Context 组织应用状态
- 推荐模式：按功能模块分离 Context

### Vue 组合模式

**1. Vue Composition API 核心模式**
- `setup()` 函数：组合式逻辑的入口点
- `ref` 和 `reactive`：声明响应式状态
- `computed`：派生状态的计算属性
- `watch` 和 `watchEffect`：响应式依赖追踪

**2. 组合式函数（Composables）**
- Vue 3 的自定义 Hooks 等价物
- 模式：`useXxx = (params) => { /* reactive logic */ return { ... } }`
- 示例：`useCounter`, `useFetch`, `useTheme`
- 优势：逻辑复用、类型安全、测试友好

**3. 依赖注入模式**
- `provide` 和 `inject` 用于跨层级通信
- 组合式函数中使用 `inject` 获取注入
- 模式：父组件 provide，子孙组件 inject

**4. 插件模式**
- 使用 `app.use()` 注册全局功能
- 封装组合式函数为插件
- 示例：路由、状态管理、国际化

### 跨框架模式

**1. 展示组件 vs 容器组件**
- 展示组件：关注 UI 渲染，接收 props
- 容器组件：管理数据和逻辑，连接存储
- 分离关注点，提高可测试性

**2. 受控 vs 非受控组件**
- 受控：状态由 React/Vue 完全管理
- 非受控：内部维护自己的状态
- 根据场景选择合适模式

**3. 状态管理模式**
- 本地状态 vs 全局状态
- 常见模式：Flux、Redux（React）、Pinia、Vuex（Vue）
- 组合式状态管理：使用 Composition API 管理全局状态

**4. 异步状态处理**
- 加载状态、错误处理、空状态
- 模式：请求 → 加载中 → 成功/失败
- 自定义 Hooks/Composables 封装异步逻辑

### 组合原则

**1. 单一职责原则**
- 每个组件/Hook 专注于一个功能
- 便于测试和维护
- 例子：一个 Hook 处理一个数据源的获取

**2. 关注点分离**
- UI 逻辑和业务逻辑分离
- 展示组件与数据获取分离
- 使用组合而非继承

**3. 最小化 API 原则**
- 组件 props 越少越好
- Hooks 参数明确，避免隐式依赖
- 清晰的接口设计

**4. 组合优于继承**
- 使用 HOC、Hooks、Mixin 组合行为
- 避免类继承带来的耦合
- 通过 Props 传递灵活配置

### 适用场景

- 构建可复用组件库
- 重构复杂组件，提取可组合逻辑
- 设计和实现设计系统组件
- 学习现代前端架构模式
- 优化组件性能和可维护性
- 团队代码审查和模式统一
