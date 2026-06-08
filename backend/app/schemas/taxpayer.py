from pydantic import BaseModel, Field


class TaxpayerRequest(BaseModel):
    niu: str = Field(..., min_length=9, max_length=15)


class TaxpayerResponse(BaseModel):
    niu: str
    legal_name: str | None
    tax_center: str | None
    status: str
    
