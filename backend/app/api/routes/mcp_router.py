from fastapi import APIRouter
from api.endpoints.mcp_endpoint import (
    chat, 
    get_tax_obligations, 
    list_tools, 
    llm_health, 
    verify_taxpayer
)

router = APIRouter()
router.add_api_route(
    "/instructions/chat",
    chat,
    summary= "Route for chatting with the LLM",
    methods=["POST"],
    tags=["LLM"]
),

router.add_api_route(
    "/health/llm",
    llm_health,
    summary= "Route for checking the health of the LLM",
    methods=["GET"],
    tags=["LLM"]
),

router.add_api_route(
    "/mcp/tools/execute/get_tax_obligations",
    get_tax_obligations,
    summary= "Route for getting the tax obligations of a taxpayer",
    methods=["POST"],
    tags=["TAX Service"]
),

router.add_api_route(
    "/mcp/tools",
    list_tools,
    summary= "Route for listing available tools",
    methods=["GET"],
    tags=["TAX Service"]
),

router.add_api_route(
    "/mcp/tools/execute/verify_taxpayer",
    verify_taxpayer,
    summary= "Route for verifying a taxpayer",
    methods=["POST"],
    tags=["TAX Service"]
)