# Project: 文件查重工具

## Overview
- Purpose: 针对两个文件进行对比，检查是否存在重复内容
- Stack: Next.js 14 + TypeScript + Prisma + PostgreSQL
- Architecture: 模块化单体架构

## Development
- Setup: 封装成直接执行的executable文件
- Tests: `pnpm test` (unit) / `pnpm test:e2e` (Playwright)
- Lint: `pnpm lint` (ESLint + Prettier)

## Code Conventions
- Style: Functional components only, no class components
- Naming: camelCase for variables, PascalCase for components, kebab-case for files
- Types: Strict TypeScript, no `any` without explicit comment
- API: Use tRPC for internal APIs, REST for external

## Architecture Rules
- State: Use Zustand for client state, React Query for server state
- Database: All DB access goes through repository layer, no direct Prisma in UI
- Errors: Use custom AppError class, never throw raw strings

## Restrictions
- DO NOT add new dependencies without team approval
- DO NOT use `console.log` in production code (use logger utility)
- DO NOT bypass TypeScript strict mode


## 功能特性

- **中文优化**：集成 jieba 分词，精准处理中文语义
- **增量写入**：每完成一组比较立即写入 Excel，避免长时间运行超时丢数据
- **段落合并**：智能合并相邻短段落，万级段落也能秒级完成
- **批量稀疏矩阵乘法**：Core 级别优化，性能与 Python 版一致
- **外部配置**：`config.ini` 统一管理所有参数，修改即生效
- **格式化报告**：汇总 Sheet + 逐对详细 Sheet，颜色标记高度相似/中度相似