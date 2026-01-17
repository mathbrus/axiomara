from agent.enums import LLMVendor


# Define supported models per vendor
# This is the single source of truth for which models are supported
SUPPORTED_MODELS = {
    LLMVendor.OPENAI: [
        "gpt-5-nano",
    ],
    # LLMVendor.ANTHROPIC: [
    #     "claude-3-opus",
    #     "claude-3-sonnet",
    #     "claude-3-haiku",
    #     "claude-3-5-sonnet",
    #     "claude-3-5-haiku",
    # ],
    LLMVendor.MOCK: [
        "mock-model"
        ],
}


def get_supported_models(vendor: LLMVendor) -> list[str]:
    """Get list of supported models for a vendor.
    
    Args
    ----
        vendor: The LLM vendor
        
    Returns
    -------
        List of supported model names for the vendor
    """
    return SUPPORTED_MODELS.get(vendor, [])


def get_vendor_from_model(model: str) -> LLMVendor:
    """Get vendor for a given model name.
    
    Args
    ----
        model: Model name
        
    Returns
    -------
        LLMVendor for the model
        
    Raises
    ------
        ValueError: If model is not found in any vendor's supported models
    """
    for vendor, models in SUPPORTED_MODELS.items():
        if model in models:
            return vendor
    raise ValueError(f"Model '{model}' not found in any vendor's supported models")

