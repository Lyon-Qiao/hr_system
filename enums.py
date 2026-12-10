from enum import Enum

class AttendanceStatus(str, Enum):
    NORMAL = "正常"
    LATE = "迟到"
    ABSENT = "缺勤"
    LEAVE = "请假"


