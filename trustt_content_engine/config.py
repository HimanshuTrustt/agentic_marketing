import os
import re
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_BASE = Path(__file__).parent


class Config:
    def __init__(self, data: dict, provider_override: str | None = None,
                 model_override: str | None = None):
        self._data = data
        self._provider = provider_override or data.get('provider', 'anthropic')
        self._model_override = model_override

    def _resolve(self, value: str) -> str:
        return re.sub(r'\$\{(\w+)\}', lambda m: os.environ.get(m.group(1), ''), value)

    @property
    def provider(self) -> str:
        return self._provider

    @property
    def api_key(self) -> str:
        return self._resolve(self._data[self._provider]['api_key'])

    @property
    def model(self) -> str:
        return self._model_override or self._data[self._provider]['model']

    @property
    def max_tokens(self) -> int:
        return self._data[self._provider]['max_tokens']

    @property
    def research_max_tokens(self) -> int:
        return self._data[self._provider]['research_max_tokens']

    @property
    def tavily_api_key(self) -> str:
        return self._resolve(self._data['tavily']['api_key'])

    @property
    def tavily_max_results(self) -> int:
        return self._data['tavily']['max_results']

    @property
    def marketingskills_dir(self) -> Path:
        return Path(self._data['paths']['marketingskills_dir'])

    @property
    def output_dir(self) -> Path:
        return Path(self._data['paths']['output_dir'])

    @property
    def company_context_path(self) -> Path:
        return Path(self._data['paths']['company_context'])

    @property
    def max_searches(self) -> int:
        return self._data['research']['max_searches']

    @property
    def news_days_back(self) -> int:
        return self._data['research']['news_days_back']

    @property
    def article_min_words(self) -> int:
        return self._data['content']['article_min_words']

    @property
    def article_max_words(self) -> int:
        return self._data['content']['article_max_words']

    @property
    def linkedin_min_words(self) -> int:
        return self._data['content']['linkedin_min_words']

    @property
    def linkedin_max_words(self) -> int:
        return self._data['content']['linkedin_max_words']


def load_config(provider: str | None = None, model: str | None = None) -> Config:
    config_path = _BASE / 'config.yaml'
    with open(config_path) as f:
        data = yaml.safe_load(f)
    return Config(data, provider_override=provider, model_override=model)
