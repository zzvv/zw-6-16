CREATE DATABASE IF NOT EXISTS housekeeping_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE housekeeping_db;

-- Users
INSERT INTO users (username, password, real_name, phone, email, role, is_active, created_at) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '管理员', '13800138000', 'admin@hk.com', 'admin', 1, NOW()),
('worker1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '王阿姨', '13900139001', 'w1@hk.com', 'worker', 1, NOW()),
('worker2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '李师傅', '13900139002', 'l1@hk.com', 'worker', 1, NOW()),
('customer1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '张先生', '13700137001', 'c1@hk.com', 'customer', 1, NOW());

-- WorkerProfiles (password for all sample users is '123456')
INSERT INTO worker_profiles (user_id, id_card, gender, age, experience, skills, service_area, rating, review_count, status, created_at) VALUES
(2, '110101199001011234', 'female', 45, 8, '日常保洁、深度清洁、擦玻璃', '朝阳区', 4.8, 12, 'approved', NOW()),
(3, '110101198505056789', 'male', 40, 10, '水电维修、管道疏通、家电清洗', '海淀区', 4.9, 20, 'approved', NOW());

-- ServiceCategories
INSERT INTO service_categories (name, description, icon, sort_order, is_active, created_at) VALUES
('日常保洁', '家庭日常清洁服务', 'Clean', 1, 1, NOW()),
('家电清洗', '空调、油烟机、洗衣机清洗', 'Monitor', 2, 1, NOW()),
('维修服务', '水电维修、管道疏通', 'Tools', 3, 1, NOW()),
('月嫂保姆', '月嫂、育儿嫂、住家保姆', 'User', 4, 1, NOW());

-- Services
INSERT INTO services (category_id, name, description, price, unit, duration, is_active, created_at) VALUES
(1, '日常保洁2小时', '包含地面、桌面、厨卫基础清洁', 120.00, '次', 120, 1, NOW()),
(1, '日常保洁4小时', '全屋深度日常清洁', 220.00, '次', 240, 1, NOW()),
(2, '空调清洗挂机', '挂机空调内外机清洗消毒', 80.00, '台', 60, 1, NOW()),
(2, '油烟机清洗', '油烟机拆洗+灶台清洁', 150.00, '台', 90, 1, NOW()),
(3, '水管维修', '水管漏水维修更换', 100.00, '次', 60, 1, NOW()),
(3, '电路检修', '电路故障排查与维修', 120.00, '次', 60, 1, NOW()),
(4, '月嫂（26天）', '专业月嫂护理服务', 12800.00, '26天', 26, 1, NOW()),
(4, '住家保姆（月）', '日常家务、做饭、照顾老人', 5000.00, '月', 30, 1, NOW());

-- Orders
INSERT INTO orders (order_no, customer_id, worker_id, service_id, address, contact_name, contact_phone, service_date, remark, price, total_amount, status, created_at, updated_at) VALUES
('HK2026052600001001', 4, 2, 1, '北京市朝阳区XX小区1号楼101', '张先生', '13700137001', DATE_ADD(NOW(), INTERVAL 1 DAY), '请带清洁工具', 120.00, 120.00, 'completed', NOW(), NOW()),
('HK2026052600001002', 4, 3, 5, '北京市海淀区YY路2号', '张先生', '13700137001', DATE_ADD(NOW(), INTERVAL 2 DAY), '晚上7点后', 100.00, 100.00, 'pending', NOW(), NOW());

-- WorkerSchedules
INSERT INTO worker_schedules (worker_id, work_date, start_time, end_time, is_available, created_at) VALUES
(2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '08:00', '18:00', 1, NOW()),
(3, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00', '19:00', 1, NOW());
