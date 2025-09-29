from typing import Dict, Any, List
from anthropic import Anthropic
from config import conf
import hashlib
import redis
import json


class AIServiceServer:

    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self.anthropic = Anthropic(api_key=conf.ANTHROPIC_API_KEY)

        self.model_info = {
            'claude-3-sonnet': {
                'version': '1.0',
                'description': 'Claude 3 Sonnet - Advanced language model for predictions',
                'capabilities': [
                    'Natural language understanding',
                    'Context-aware predictions',
                    'Multi-turn dialogue'
                ]
            }
        }

    def _get_cache_key(self, model_id: str, input_data: list) -> str:
        """Generate cache key for predictions"""
        data_hash = hashlib.md5(str(input_data).encode()).hexdigest()
        return f"prediction:{model_id}:{data_hash}"

    def _cache_prediction(self, cache_key: str, prediction: Dict[str, Any], ttl: int = 3600):
        """Cache prediction result"""

        try:
            self.redis_client.setex(
                cache_key,
                ttl,
                json.dumps(prediction)
            )

        except Exception as e:
            print(f"Cache error: {e}")

    def _get_cached_prediction(self, cache_key: str) -> Dict[str, Any]:
        """Get cached prediction"""

        try:
            cached = self.redis_client.get(cache_key)

            if cached:
                return json.loads(cached.decode())

        except Exception as e:
            print(f"Cache retrieval error: {e}")

        return None

    def _format_prompt(self, input_data: List[float], metadata: Dict[str, str] = None) -> str:
        """Format the input data into a prompt for Claude"""

        prompt = f"Based on the following vital signs and measurements: {input_data}\n"

        if metadata:
            prompt += f"Additional context: {metadata}\n"

        prompt += "\nPlease analyze this data and provide:\n"
        prompt += "1. Risk assessment (as a percentage)\n"
        prompt += "2. Confidence level in the prediction\n"
        prompt += "3. Key factors contributing to this assessment\n"
        prompt += "\nFormat your response as a JSON object."

        return prompt

    async def predict(self, input_data: list, model_id: str = 'claude-3-sonnet', metadata: Dict[str, str] = None) -> Dict[str, Any]:
        """Make a prediction using Claude"""

        try:
            cache_key = self._get_cache_key(model_id, input_data)
            cached_result = self._get_cached_prediction(cache_key)

            if cached_result:
                return {**cached_result, "from_cache": True}

            prompt = self._format_prompt(input_data, metadata)

            message = await self.anthropic.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            try:
                response_content = message.content[0].text
                prediction_data = json.loads(response_content)

                result = {
                    'predictions': [prediction_data.get('risk_assessment', 0)],
                    'confidence': prediction_data.get('confidence_level', 0),
                    'factors': prediction_data.get('key_factors', []),
                    'model_version': self.model_info[model_id]['version'],
                    'from_cache': False
                }

                self._cache_prediction(cache_key, result)

                return result

            except json.JSONDecodeError:
                return {
                    'error': 'Failed to parse Claude response',
                    'raw_response': response_content
                }

        except Exception as e:
            return {'error': str(e)}
