# zw-006 家政服务平台 (Housekeeping Service Platform)

## 技术栈
- 后端：Python 3.11 + FastAPI + SQLAlchemy + MySQL 8
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router
- 数据库：MySQL 8

## 功能
- 客户：浏览服务分类、预约服务、查看订单、评价服务
- 家政人员：管理个人资料、查看任务、接受/完成订单、管理排班
- 管理员：数据看板、用户管理、订单分配、服务分类与项目管理

## 快速开始
1. 创建 MySQL 数据库并导入 `backend/sql/init.sql`
2. 后端：`cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
3. 前端：`cd frontend && npm install && npm run dev`
4. 访问 http://localhost:5173
- 管理员账号：admin / 123456
- 家政人员账号：worker1 / 123456, worker2 / 123456
- 客户账号：customer1 / 123456
