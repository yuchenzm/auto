# -*- coding: utf-8 -*-
"""
代理管理器 - 支持代理IP轮换和连接测试
"""
import requests
import random
import time
from typing import List, Dict, Optional
import threading
import json


class ProxyManager:
    def __init__(self, config_file: str = "config.json"):
        """
        初始化代理管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config = self.load_config(config_file)
        self.proxy_config = self.config.get('proxy', {})
        self.proxy_list = self.proxy_config.get('proxy_list', [])
        self.working_proxies = []
        self.current_proxy = None
        self.test_url = self.proxy_config.get('test_url', 'http://httpbin.org/ip')
        self.enabled = self.proxy_config.get('enabled', False)
        
    def load_config(self, config_file: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return {}
    
    def test_proxy(self, proxy: str, timeout: int = 10) -> bool:
        """
        测试代理是否可用
        
        Args:
            proxy: 代理地址
            timeout: 超时时间
            
        Returns:
            bool: 代理是否可用
        """
        try:
            proxies = {
                'http': proxy,
                'https': proxy
            }
            
            response = requests.get(
                self.test_url,
                proxies=proxies,
                timeout=timeout,
                verify=False
            )
            
            if response.status_code == 200:
                print(f"✅ 代理可用: {proxy}")
                return True
            else:
                print(f"❌ 代理不可用: {proxy} (状态码: {response.status_code})")
                return False
                
        except Exception as e:
            print(f"❌ 代理测试失败: {proxy} (错误: {e})")
            return False
    
    def test_all_proxies(self) -> List[str]:
        """
        测试所有代理的可用性
        
        Returns:
            List[str]: 可用的代理列表
        """
        if not self.enabled or not self.proxy_list:
            return []
        
        print("🔍 开始测试代理连接...")
        working_proxies = []
        
        for proxy in self.proxy_list:
            if self.test_proxy(proxy):
                working_proxies.append(proxy)
        
        self.working_proxies = working_proxies
        print(f"✅ 发现 {len(working_proxies)} 个可用代理")
        return working_proxies
    
    def get_random_proxy(self) -> Optional[str]:
        """
        获取随机代理
        
        Returns:
            Optional[str]: 随机代理地址或None
        """
        if not self.enabled or not self.working_proxies:
            return None
        
        proxy = random.choice(self.working_proxies)
        self.current_proxy = proxy
        return proxy
    
    def get_next_proxy(self) -> Optional[str]:
        """
        获取下一个代理（轮换）
        
        Returns:
            Optional[str]: 下一个代理地址或None
        """
        if not self.enabled or not self.working_proxies:
            return None
        
        if self.current_proxy and self.current_proxy in self.working_proxies:
            current_index = self.working_proxies.index(self.current_proxy)
            next_index = (current_index + 1) % len(self.working_proxies)
            self.current_proxy = self.working_proxies[next_index]
        else:
            self.current_proxy = self.working_proxies[0]
        
        return self.current_proxy
    
    def remove_bad_proxy(self, proxy: str):
        """
        移除坏的代理
        
        Args:
            proxy: 要移除的代理地址
        """
        if proxy in self.working_proxies:
            self.working_proxies.remove(proxy)
            print(f"🗑️ 移除无效代理: {proxy}")
        
        if proxy == self.current_proxy:
            self.current_proxy = None
    
    def get_proxy_dict(self, proxy: str) -> Dict[str, str]:
        """
        获取代理字典格式
        
        Args:
            proxy: 代理地址
            
        Returns:
            Dict[str, str]: 代理字典
        """
        return {
            'http': proxy,
            'https': proxy
        }


class UserBehaviorSimulator:
    """用户行为模拟器"""
    
    def __init__(self):
        self.reading_patterns = [
            (2, 5),    # 快速浏览
            (3, 8),    # 正常阅读
            (5, 12),   # 仔细阅读
            (8, 15)    # 深度阅读
        ]
    
    def simulate_reading(self, content_length: int = 100) -> float:
        """
        模拟阅读时间
        
        Args:
            content_length: 内容长度
            
        Returns:
            float: 模拟的阅读时间
        """
        # 根据内容长度选择阅读模式
        if content_length < 50:
            reading_time = random.uniform(*self.reading_patterns[0])
        elif content_length < 200:
            reading_time = random.uniform(*self.reading_patterns[1])
        elif content_length < 500:
            reading_time = random.uniform(*self.reading_patterns[2])
        else:
            reading_time = random.uniform(*self.reading_patterns[3])
        
        return reading_time
    
    def simulate_typing_pattern(self, text: str) -> List[float]:
        """
        模拟打字模式
        
        Args:
            text: 要输入的文本
            
        Returns:
            List[float]: 每个字符的输入延迟
        """
        delays = []
        for i, char in enumerate(text):
            if char == ' ':
                # 空格稍微慢一点
                delay = random.uniform(0.1, 0.3)
            elif char in ',.!?;:':
                # 标点符号前稍作停顿
                delay = random.uniform(0.15, 0.4)
            elif i > 0 and text[i-1] == ' ':
                # 单词开始稍微慢一点
                delay = random.uniform(0.08, 0.2)
            else:
                # 正常字符
                delay = random.uniform(0.05, 0.15)
            
            # 偶尔模拟思考停顿
            if random.random() < 0.05:  # 5% 概率
                delay += random.uniform(0.5, 2.0)
            
            delays.append(delay)
        
        return delays
    
    def simulate_mouse_movement(self, driver, element=None):
        """
        模拟自然的鼠标移动
        
        Args:
            driver: WebDriver实例
            element: 目标元素
        """
        from selenium.webdriver.common.action_chains import ActionChains
        
        action = ActionChains(driver)
        
        if element:
            # 移动到元素附近，但不是正中心
            size = element.size
            location = element.location
            
            # 在元素范围内随机偏移
            offset_x = random.randint(-size['width']//4, size['width']//4)
            offset_y = random.randint(-size['height']//4, size['height']//4)
            
            # 分段移动，模拟真实鼠标轨迹
            steps = random.randint(3, 8)
            for i in range(steps):
                intermediate_x = location['x'] + (offset_x * i // steps) + random.randint(-5, 5)
                intermediate_y = location['y'] + (offset_y * i // steps) + random.randint(-5, 5)
                
                action.move_by_offset(
                    intermediate_x // steps,
                    intermediate_y // steps
                ).perform()
                
                time.sleep(random.uniform(0.01, 0.05))
        
    def simulate_scroll_behavior(self, driver):
        """
        模拟自然的滚动行为
        
        Args:
            driver: WebDriver实例
        """
        # 随机滚动方向和距离
        scroll_directions = ['up', 'down']
        direction = random.choice(scroll_directions)
        
        if direction == 'down':
            scroll_distance = random.randint(100, 500)
            driver.execute_script(f"window.scrollBy(0, {scroll_distance});")
        else:
            scroll_distance = random.randint(100, 300)
            driver.execute_script(f"window.scrollBy(0, -{scroll_distance});")
        
        # 滚动后稍作停留
        time.sleep(random.uniform(0.5, 2.0))
    
    def simulate_page_interaction(self, driver):
        """
        模拟页面交互行为
        
        Args:
            driver: WebDriver实例
        """
        interactions = [
            self.simulate_scroll_behavior,
            lambda d: time.sleep(random.uniform(1, 3)),  # 停留
        ]
        
        # 随机选择1-3个交互行为
        selected_interactions = random.sample(interactions, random.randint(1, min(2, len(interactions))))
        
        for interaction in selected_interactions:
            try:
                interaction(driver)
            except Exception as e:
                print(f"交互模拟失败: {e}")
                continue


if __name__ == "__main__":
    # 测试代理管理器
    proxy_manager = ProxyManager()
    if proxy_manager.enabled:
        working_proxies = proxy_manager.test_all_proxies()
        if working_proxies:
            print(f"可用代理: {working_proxies}")
            random_proxy = proxy_manager.get_random_proxy()
            print(f"随机代理: {random_proxy}")
    
    # 测试用户行为模拟器
    behavior_sim = UserBehaviorSimulator()
    reading_time = behavior_sim.simulate_reading(200)
    print(f"模拟阅读时间: {reading_time:.2f}s")
    
    typing_delays = behavior_sim.simulate_typing_pattern("Hello World!")
    print(f"打字延迟模式: {[f'{d:.3f}' for d in typing_delays]}")