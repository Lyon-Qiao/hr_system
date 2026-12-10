from pydantic import BaseModel, Field

class EmployeesQuery(BaseModel):
    employee_no: str | None = Field(
        default=None, min_length=1, max_length=50, pattern=r"\S"
    )
    name: str | None = Field(
        default=None, min_length=1, max_length=50, pattern=r"\S"
    )
    department_id: int | None = Field(default=None, gt=0)
    archive: str = Field(default='未归档',min_length=1, max_length=10, pattern=r"\S")
    # 默认第 1 页，每页 20 条。每页条数最多 100。
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

class EmployeeInfo(BaseModel):
    name: str
    position: str | None
    department: str
    role: str
    achieve: str | None
    latest_salary_month: str | None

class EmployeeCreate(BaseModel):
    # 工号和姓名必填，最多 50 个字符，至少包含一个非空白字符。
    employee_no: str = Field(min_length=1, max_length=50, pattern=r"\S")
    name: str = Field(min_length=1, max_length=50, pattern=r"\S")
    position: str | None = Field(default=None, max_length=50)
    # 必须提供部门和角色 ID，且都是正整数。
    department_id: int = Field(gt=0, strict=True)
    role_id: int = Field(gt=0, strict=True)

class EmployeeUpdate(BaseModel):
    # 每个字段都可以省略。传了姓名时，要符合长度和内容要求。
    name: str | None = Field(
        default=None, min_length=1, max_length=50, pattern=r"\S"
    )
    position: str | None = Field(default=None, max_length=50)
    department_id: int | None = Field(default=None, gt=0, strict=True)
    role_id: int | None = Field(default=None, gt=0, strict=True)
    archived: bool | None = Field(default=None, strict=True)
