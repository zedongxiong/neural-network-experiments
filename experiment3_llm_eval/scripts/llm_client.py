"""
统一大模型 API 客户端
"""
import os, time, json, yaml
from pathlib import Path
import requests

BASE = Path(__file__).resolve().parent.parent

# 加载 .env 文件（如果存在）
env_path = BASE / ".env"
if env_path.exists():
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip("\"'")
                if k and v and not os.environ.get(k):
                    os.environ[k] = v

def load_config():
    """加载模型配置"""
    config_path = BASE / "config" / "models.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def get_model_config(model_name):
    """获取指定模型的配置，API Key从环境变量读取"""
    config = load_config()
    model_cfg = config["models"][model_name]

    api_key = os.environ.get(model_cfg["api_key_env"])
    if not api_key:
        raise ValueError(f"环境变量 {model_cfg['api_key_env']} 未设置")

    return {
        "api_key": api_key,
        "base_url": model_cfg["base_url"],
        "model_id": model_cfg["model_id"],
        "rate_limit": model_cfg["rate_limit"],
        "max_tokens": model_cfg.get("max_tokens", 100),
        "timeout": model_cfg.get("timeout", 60),
    }


class LLMClient:
    """统一大模型调用客户端"""

    def __init__(self, model_name: str):
        cfg = get_model_config(model_name)
        self.model_name = model_name
        self.api_key = cfg["api_key"]
        self.base_url = cfg["base_url"]
        self.model_id = cfg["model_id"]
        self.rate_limit = cfg["rate_limit"]
        self.max_tokens = cfg["max_tokens"]
        self.timeout = cfg["timeout"]
        self.last_call_time = 0

    def _rate_limit_wait(self):
        """速率控制"""
        elapsed = time.time() - self.last_call_time
        if elapsed < self.rate_limit:
            time.sleep(self.rate_limit - elapsed)

    def predict(self, messages, max_tokens=50, temperature=0):
        """
        统一预测接口

        参数:
            messages: [{"role": "user", "content": "..."}]
                     或 [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
            max_tokens: 输出最大长度
            temperature: 0=确定性输出

        返回:
            {"text": str, "response_time": float, "token_usage": dict, "success": bool, "error": str}
        """
        self._rate_limit_wait()
        start = time.time()

        # 构建请求
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            elapsed = time.time() - start

            # 提取文本：优先用 content（推理模型的答案在这里）
            # reasoning_content 只用于调试，不参与答案提取
            msg = data["choices"][0]["message"]
            text = msg.get("content", "").strip() or ""
            reasoning = msg.get("reasoning_content", "").strip() or ""

            # token用量
            usage = data.get("usage", {})

            self.last_call_time = time.time()
            result = {
                "text": text,
                "response_time": round(elapsed, 3),
                "token_usage": {
                    "prompt": usage.get("prompt_tokens", 0),
                    "completion": usage.get("completion_tokens", 0),
                    "total": usage.get("total_tokens", 0),
                    "reasoning": usage.get("completion_tokens_details", {}).get("reasoning_tokens", 0) if isinstance(usage.get("completion_tokens_details"), dict) else 0,
                },
                "success": True,
                "error": None,
            }
            if reasoning:
                result["reasoning"] = reasoning
            return result

        except requests.exceptions.Timeout:
            elapsed = time.time() - start
            return {"text": "", "response_time": round(elapsed, 3), "token_usage": {},
                    "success": False, "error": "请求超时"}
        except requests.exceptions.HTTPError as e:
            elapsed = time.time() - start
            status = e.response.status_code if e.response is not None else "?"
            body = e.response.text[:200] if e.response is not None else ""
            return {"text": "", "response_time": round(elapsed, 3), "token_usage": {},
                    "success": False, "error": f"HTTP {status}: {body}"}
        except Exception as e:
            elapsed = time.time() - start
            return {"text": "", "response_time": round(elapsed, 3), "token_usage": {},
                    "success": False, "error": str(e)}

    def classify(self, sentence: str, prompt_template: dict, max_tokens: int = 50) -> dict:
        """
        统一分类接口

        参数:
            sentence: 新闻标题
            prompt_template: {"system": "...", "user": "..."}
            max_tokens: 输出最大token数

        返回:
            {"text": str, "predicted_label": str, "response_time": float, ...}
        """
        system_prompt = prompt_template.get("system", "")
        user_prompt = prompt_template["user"].format(sentence=sentence)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        result = self.predict(messages, max_tokens=max_tokens)

        if result["success"]:
            result["predicted_label"] = result["text"]
        else:
            result["predicted_label"] = "PARSE_FAILED"

        return result