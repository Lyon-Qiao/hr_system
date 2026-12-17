-- =============================================================
-- 考勤软删除字段迁移
-- 适用：MySQL 8.0+
-- 说明：为 attendance_records 增加 deleted 软删除标记。
--       已有数据默认 deleted = 0（正常），无需额外回填。
--       只需在已有库上执行一次；新库直接执行 init.sql 即可。
-- =============================================================

ALTER TABLE attendance_records
  ADD COLUMN deleted TINYINT(1) NOT NULL DEFAULT 0
  COMMENT '软删除标记：0 正常 / 1 已删除'
  AFTER status;
