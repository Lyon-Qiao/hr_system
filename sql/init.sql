-- =============================================================
-- 智联人事管理系统 · 建表脚本
-- 适用：MySQL 8.0+，字符集 utf8mb4
-- 说明：本脚本会先删除同名表，仅用于初始化空库
--       与应用的 SQLAlchemy 模型基本一致，并额外收紧了
--       employee_no 非空唯一、角色名唯一等业务约束
-- =============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS attendance_records;
DROP TABLE IF EXISTS salaries;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS roles;

SET FOREIGN_KEY_CHECKS = 1;

-- -------------------------------------------------------------
-- 部门
-- -------------------------------------------------------------
CREATE TABLE departments (
  id   INT         NOT NULL AUTO_INCREMENT,
  name VARCHAR(50) NOT NULL COMMENT '部门名称',
  PRIMARY KEY (id),
  UNIQUE KEY uq_departments_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部门';

-- -------------------------------------------------------------
-- 角色
-- -------------------------------------------------------------
CREATE TABLE roles (
  id   INT         NOT NULL AUTO_INCREMENT,
  name VARCHAR(50) NOT NULL COMMENT '角色名称',
  PRIMARY KEY (id),
  UNIQUE KEY uq_roles_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='业务角色';

-- -------------------------------------------------------------
-- 员工（部门、角色为外键；归档为状态标记，不做物理删除）
-- -------------------------------------------------------------
CREATE TABLE employees (
  id          INT         NOT NULL AUTO_INCREMENT,
  employee_no VARCHAR(50) NOT NULL COMMENT '工号，全局唯一',
  name        VARCHAR(50) NOT NULL COMMENT '员工姓名',
  position    VARCHAR(50) DEFAULT NULL COMMENT '岗位',
  achieve     VARCHAR(50) DEFAULT NULL COMMENT '归档状态：未归档 / 已归档',
  dept_id     INT         NOT NULL COMMENT '所属部门',
  role_id     INT         NOT NULL COMMENT '业务角色',
  PRIMARY KEY (id),
  UNIQUE KEY uq_employees_no (employee_no),
  KEY idx_employees_dept (dept_id),
  KEY idx_employees_role (role_id),
  CONSTRAINT fk_employees_dept FOREIGN KEY (dept_id) REFERENCES departments (id),
  CONSTRAINT fk_employees_role FOREIGN KEY (role_id) REFERENCES roles (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工档案';

-- -------------------------------------------------------------
-- 月薪资（同一员工同一月份唯一；金额单位：元）
-- -------------------------------------------------------------
CREATE TABLE salaries (
  id             INT         NOT NULL AUTO_INCREMENT,
  employee_id    INT         NOT NULL,
  department_id  INT         NOT NULL COMMENT '写入时复制的所属部门',
  month          VARCHAR(7)  NOT NULL COMMENT '月份，如 2026-04',
  monthly_amount INT         NOT NULL COMMENT '月薪（元）',
  PRIMARY KEY (id),
  UNIQUE KEY uq_salaries_emp_month (employee_id, month),
  KEY idx_salaries_dept (department_id),
  CONSTRAINT fk_salaries_emp FOREIGN KEY (employee_id) REFERENCES employees (id),
  CONSTRAINT fk_salaries_dept FOREIGN KEY (department_id) REFERENCES departments (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='月薪资';

-- -------------------------------------------------------------
-- 日考勤（一名员工一天至多一条；迟到、缺勤计入异常）
-- 注：date 当前为 datetime（沿用现有实现），已存在的时间部分
--     不影响按天判重（应用层按当天 0 点~23:59:59 检查）
-- -------------------------------------------------------------
CREATE TABLE attendance_records (
  id            INT         NOT NULL AUTO_INCREMENT,
  employee_id   INT         NOT NULL,
  department_id INT         NOT NULL COMMENT '写入时复制的所属部门',
  date          DATETIME    NOT NULL COMMENT '考勤日期',
  status        VARCHAR(50) NOT NULL COMMENT '正常 / 迟到 / 缺勤',
  deleted       TINYINT(1)  NOT NULL DEFAULT 0 COMMENT '软删除标记：0 正常 / 1 已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uq_attendance_emp_date (employee_id, date),
  KEY idx_attendance_dept (department_id),
  CONSTRAINT fk_attendance_emp FOREIGN KEY (employee_id) REFERENCES employees (id),
  CONSTRAINT fk_attendance_dept FOREIGN KEY (department_id) REFERENCES departments (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='日考勤';
