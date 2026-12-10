from pydantic import BaseModel

class RoleCreate(BaseModel):
    name: str

class RoleUpdate(BaseModel):
    name: str

class RoleData(BaseModel):
    id: int
    name: str

class RoleDetailData(RoleData):
    member_count: int

class RoleListItem(RoleData):
    member_count: int

class RoleListData(BaseModel):
    items: list[RoleListItem]
    total: int

class RoleResponse(BaseModel):
    code: int
    message: str
    data: RoleData

class RoleDetailResponse(BaseModel):
    code: int
    message: str
    data: RoleDetailData

class RoleListResponse(BaseModel):
    code: int
    message: str
    data: RoleListData

class RoleDeleteData(BaseModel):
    deleted: bool

class RoleDeleteResponse(BaseModel):
    code: int
    message: str
    data: RoleDeleteData
