# -*- coding: utf-8 -*-
import os
import json
from openai import OpenAI
from typing import Optional

# 从环境变量中读取，如果没有配置，就默认使用硅基流动（为了让你本地方便演示）
API_KEY = os.getenv("API_KEY", "这里填你本地的硅基Key方便测试")
BASE_URL = os.getenv("BASE_URL", "https://api.siliconflow.cn/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-7B-Instruct")

client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)

def call_llm(prompt: str) -> Optional[str]:
    """负责生成名字的接口"""
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个网名生成器助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"\n[接口报错]: {e}")
        return None