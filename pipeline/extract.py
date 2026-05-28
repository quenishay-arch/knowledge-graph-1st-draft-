import os

import instructor
from openai import OpenAI

from pipeline.config import DEPLOYMENT
from pipeline.models import CurriculumExtraction
from pipeline.prompts import SYSTEM_PROMPT
from pipeline.validate import validate_schema


def _azure_v1_base_url(endpoint: str) -> str:
    endpoint = endpoint.strip().rstrip("/")
    if "/openai/deployments/" in endpoint:
        endpoint = endpoint.split("/openai/deployments/")[0].rstrip("/")
    if endpoint.endswith("/openai/v1"):
        return endpoint + "/"
    if endpoint.endswith("/openai"):
        return endpoint + "/v1/"
    return endpoint + "/openai/v1/"


def get_llm_client() -> instructor.Instructor:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    key = os.getenv("AZURE_OPENAI_API_KEY")
    if not endpoint or not key:
        raise ValueError(
            "Missing AZURE_OPENAI_ENDPOINT or AZURE_OPENAI_API_KEY"
        )
    return instructor.from_openai(
        OpenAI(api_key=key, base_url=_azure_v1_base_url(endpoint))
    )


def extract_entities(
    client: instructor.Instructor,
    chunk: dict,
    *,
    model: str | None = None,
) -> CurriculumExtraction:
    """Run LLM extraction on one chunk and return validated entities."""
    deployment = model or DEPLOYMENT
    user_content = chunk.get("content", "")
    if chunk.get("unit_title"):
        user_content = f"Unit: {chunk['unit_title']}\n\n{user_content}"

    response = client.chat.completions.create(
        model=deployment,
        response_model=CurriculumExtraction,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
    )
    data = response.model_dump()
    if not data.get("unit_title") and chunk.get("unit_title"):
        data["unit_title"] = chunk["unit_title"]
    return validate_schema(data)
