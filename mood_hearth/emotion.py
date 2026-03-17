import re
import random
from typing import Tuple, List

class EmotionEngine:
    def __init__(self):
        # 预留用于初始化本地轻量级模型 (如 DistilBERT) 或 API 的逻辑
        self.model_loaded = False
        
        # 简单的基于词典的占位情绪分析（仅作示例，后续可替换为 Transformers）
        self.positive_words = {"开心", "快乐", "美好", "阳光", "希望", "激动", "治愈", "舒适", "平静", "感恩", "爱", "喜欢", "温暖"}
        self.negative_words = {"难过", "伤心", "痛苦", "抑郁", "焦虑", "疲惫", "绝望", "生气", "愤怒", "烦躁", "压力", "累", "孤单"}
        
    def analyze(self, text: str) -> Tuple[float, List[str]]:
        """
        分析输入文本的情绪分和关键词
        :param text: 用户输入的随笔内容
        :return: (情绪分 0.0-1.0, [核心关键词列表 1-3个])
        """
        if not text.strip():
            return 0.5, ["空白"]
            
        # TODO: 替换为真实的 NLP 情绪打分和关键词提取
        score = self._mock_sentiment_analysis(text)
        keywords = self._mock_keyword_extraction(text)
        
        return score, keywords
        
    def _mock_sentiment_analysis(self, text: str) -> float:
        """简单的基于词典的情绪打分 (0.0=极负面, 0.5=中性, 1.0=极正面)"""
        pos_count = sum(1 for word in self.positive_words if word in text)
        neg_count = sum(1 for word in self.negative_words if word in text)
        
        if pos_count == 0 and neg_count == 0:
            # 引入一点随机性，避免总是绝对的中性
            return 0.45 + random.random() * 0.1
            
        total = pos_count + neg_count
        # 基础分 0.5，加上正负面词的偏移
        score = 0.5 + (pos_count - neg_count) / (total * 2.0)
        
        # 限制在 0.0 到 1.0 之间
        return max(0.0, min(1.0, score))
        
    def _mock_keyword_extraction(self, text: str) -> List[str]:
        """简单的关键词提取 (正则分词 + 随机抽取/词典匹配)"""
        # 提取所有中文词汇 (假设简单的2个字以上的组合，这里仅用占位逻辑)
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
        
        # 优先从情绪词典里挑
        matched_words = [w for w in words if w in self.positive_words or w in self.negative_words]
        
        if matched_words:
            # 去重并最多取3个
            keywords = list(set(matched_words))[:3]
        else:
            if words:
                keywords = list(set(words))[:3]
            else:
                keywords = ["日常"]
                
        return keywords
