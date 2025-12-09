import pandas as pd
import time
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
import os
import glob
import json
import requests
import cv2
import numpy as np
from PIL import Image
import io
import base64
import ddddocr
import subprocess
import platform
import undetected_chromedriver as uc

class AutoLogin:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.action = None
        self.ocr = None
        self.current_proxy = None
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15'
        ]
        self.proxy_list = []
        self.load_config()
        self.setup_ocr()
        self.setup_chrome()
    
    def load_config(self):
        """加载配置文件"""
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"配置文件加载失败，使用默认配置: {e}")
            self.config = {"settings": {"implicit_wait": 10, "explicit_wait": 15, "retry_count": 3, "delay_between_accounts": 3}}
    
    def setup_ocr(self):
        """设置OCR识别器"""
        try:
            self.ocr = ddddocr.DdddOcr()
            print("OCR识别器初始化成功")
        except Exception as e:
            print(f"OCR识别器初始化失败: {e}")
    
    def get_random_user_agent(self):
        """获取随机User-Agent"""
        return random.choice(self.user_agents)
    
    def setup_chrome(self):
        """设置增强版Chrome浏览器，对抗反爬虫检测"""
        try:
            # 使用undetected-chromedriver
            options = uc.ChromeOptions()
            
            # 基础反检测设置
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            # 注意：undetected-chromedriver会自动处理反自动化检测，不需要手动添加这些参数
            # options.add_experimental_option("excludeSwitches", ["enable-automation"])
            # options.add_experimental_option('useAutomationExtension', False)
            
            # 随机用户代理
            user_agent = self.get_random_user_agent()
            options.add_argument(f'--user-agent={user_agent}')
            print(f"使用User-Agent: {user_agent}")
            
            # 窗口大小随机化
            window_width = random.randint(1200, 1920)
            window_height = random.randint(800, 1080)
            options.add_argument(f'--window-size={window_width},{window_height}')
            
            # 禁用图片加载以提高速度（可选）
            # options.add_experimental_option("prefs", {"profile.managed_default_content_settings.images": 2})
            
            # 代理设置
            if self.proxy_list and len(self.proxy_list) > 0:
                proxy = random.choice(self.proxy_list)
                options.add_argument(f'--proxy-server={proxy}')
                self.current_proxy = proxy
                print(f"使用代理: {proxy}")
            
            # 启动浏览器 - 简化参数
            self.driver = uc.Chrome(options=options)
            
            # 设置隐式等待
            implicit_wait = self.config.get('settings', {}).get('implicit_wait', 10)
            self.driver.implicitly_wait(implicit_wait)
            
            # 设置显式等待
            explicit_wait = self.config.get('settings', {}).get('explicit_wait', 15)
            self.wait = WebDriverWait(self.driver, explicit_wait)
            
            # 设置动作链
            self.action = ActionChains(self.driver)
            
            # 执行反检测脚本（使用execute_script而不是CDP）
            try:
                self.driver.execute_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                    
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5],
                    });
                    
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['zh-CN', 'zh', 'en'],
                    });
                    
                    window.chrome = {
                        runtime: {},
                    };
                    
                    Object.defineProperty(navigator, 'permissions', {
                        get: () => ({
                            query: () => Promise.resolve({ state: 'granted' }),
                        }),
                    });
                """)
            except Exception as e:
                print(f"反检测脚本执行失败（可忽略）: {e}")
            
            print("增强版Chrome浏览器启动成功")
            
        except Exception as e:
            print(f"Chrome浏览器启动失败: {e}")
            # 回退到普通selenium
            self.setup_fallback_chrome()
    
    def setup_fallback_chrome(self):
        """回退到普通Chrome设置"""
        try:
            print("正在使用普通Chrome驱动...")
            chrome_options = Options()
            
            # 基础设置
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            user_agent = self.get_random_user_agent()
            chrome_options.add_argument(f'--user-agent={user_agent}')
            
            # 窗口大小
            window_width = random.randint(1200, 1920)
            window_height = random.randint(800, 1080)
            chrome_options.add_argument(f'--window-size={window_width},{window_height}')
            
            # 尝试启动普通Chrome
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
            except Exception as e:
                print(f"Chrome驱动启动失败，尝试使用webdriver-manager: {e}")
                # 使用webdriver-manager自动下载驱动
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 执行反检测脚本
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # 设置等待
            self.wait = WebDriverWait(self.driver, 15)
            self.action = ActionChains(self.driver)
            print("普通Chrome浏览器启动成功")
            
        except Exception as e:
            print(f"所有Chrome浏览器启动方式都失败: {e}")
            raise Exception("无法启动Chrome浏览器，请检查Chrome是否已安装")
    
    def read_urls_excel(self, folder_path):
        """读取文件夹中的网址Excel文件"""
        try:
            print(f"正在搜索Excel文件，路径: {folder_path}")
            excel_files = glob.glob(os.path.join(folder_path, "*.xlsx"))
            excel_files.extend(glob.glob(os.path.join(folder_path, "*.xls")))
            
            print(f"找到Excel文件: {excel_files}")
            
            if not excel_files:
                raise FileNotFoundError("文件夹中没有找到Excel文件")
            
            # 查找包含网址的文件
            for file_path in excel_files:
                print(f"正在检查文件: {file_path}")
                try:
                    df = pd.read_excel(file_path)
                    print(f"文件读取成功，形状: {df.shape}")
                    print(f"列名: {list(df.columns)}")
                    
                    # 检查是否包含网址列
                    url_columns = [col for col in df.columns if '网址' in str(col) or 'url' in str(col).lower() or 'URL' in str(col)]
                    print(f"找到网址相关列: {url_columns}")
                    
                    if url_columns:
                        print(f"✅ 找到网址文件: {file_path}")
                        return df, file_path
                    else:
                        print(f"⚠️ 文件 {file_path} 不包含网址列")
                        
                except Exception as e:
                    print(f"❌ 读取文件 {file_path} 失败: {e}")
                    continue
            
            # 如果没有找到明确的网址列，使用第一个Excel文件
            if excel_files:
                first_file = excel_files[0]
                try:
                    df = pd.read_excel(first_file)
                    print(f"⚠️ 未找到网址列，使用第一个文件: {first_file}")
                    return df, first_file
                except Exception as e:
                    print(f"❌ 读取第一个文件也失败: {e}")
                    raise
            else:
                raise FileNotFoundError("没有找到可用的Excel文件")
            
        except Exception as e:
            print(f"❌ 读取网址Excel文件失败: {e}")
            raise
    
    def read_config_excel(self, folder_path):
        """读取文件夹中的配置表Excel文件"""
        try:
            excel_files = glob.glob(os.path.join(folder_path, "*.xlsx"))
            excel_files.extend(glob.glob(os.path.join(folder_path, "*.xls")))
            
            for file_path in excel_files:
                try:
                    df = pd.read_excel(file_path)
                    # 检查是否包含账号密码列
                    columns = [str(col).lower() for col in df.columns]
                    if any('账号' in col or 'user' in col or '用户' in col for col in columns) and \
                       any('密码' in col or 'pass' in col or 'pwd' in col for col in columns):
                        print(f"找到配置文件: {file_path}")
                        return df, file_path
                except Exception as e:
                    print(f"读取文件 {file_path} 失败: {e}")
                    continue
            
            raise FileNotFoundError("没有找到包含账号密码的配置文件")
            
        except Exception as e:
            print(f"读取配置Excel文件失败: {e}")
            raise
    
    def human_like_delay(self, min_delay=0.5, max_delay=2.0):
        """模拟人类操作的随机延迟"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def human_like_typing(self, element, text, min_delay=0.05, max_delay=0.15):
        """模拟人类打字"""
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(min_delay, max_delay))
    
    def detect_captcha(self):
        """检测页面中的验证码"""
        captcha_selectors = [
            'img[src*="captcha"]',
            'img[src*="verifycode"]', 
            'img[src*="verify"]',
            'img[alt*="验证码"]',
            'img[alt*="captcha"]',
            '.captcha img',
            '.verify-code img',
            '.verification-code img',
            '#captcha-img',
            '#verify-img'
        ]
        
        for selector in captcha_selectors:
            try:
                captcha_img = self.driver.find_element(By.CSS_SELECTOR, selector)
                if captcha_img.is_displayed():
                    return captcha_img
            except NoSuchElementException:
                continue
        
        return None
    
    def solve_image_captcha(self, captcha_img):
        """解决图片验证码"""
        try:
            if not self.ocr:
                print("OCR未初始化，无法识别验证码")
                return None
            
            # 获取验证码图片
            screenshot = captcha_img.screenshot_as_png
            image = Image.open(io.BytesIO(screenshot))
            
            # 预处理图片
            image = image.convert('RGB')
            img_array = np.array(image)
            
            # 转换为OpenCV格式
            img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # 图片预处理：去噪、二值化
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            
            # 高斯模糊去噪
            blur = cv2.GaussianBlur(gray, (3, 3), 0)
            
            # 自适应阈值二值化
            binary = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            
            # 形态学操作去噪
            kernel = np.ones((2,2), np.uint8)
            clean = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            
            # 转回PIL格式
            processed_img = Image.fromarray(clean)
            
            # OCR识别
            img_bytes = io.BytesIO()
            processed_img.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            result = self.ocr.classification(img_bytes.read())
            print(f"验证码识别结果: {result}")
            return result
            
        except Exception as e:
            print(f"图片验证码识别失败: {e}")
            return None
    
    def handle_slider_captcha(self):
        """处理滑动验证码"""
        try:
            # 查找滑动验证码相关元素
            slider_selectors = [
                '.nc_iconfont',  # 淘宝滑块
                '.slide-button', 
                '.slider-button',
                '.drag-btn',
                '.nc-lang-cnt'
            ]
            
            slider = None
            for selector in slider_selectors:
                try:
                    slider = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if slider.is_displayed():
                        break
                except NoSuchElementException:
                    continue
            
            if not slider:
                return False
            
            print("检测到滑动验证码，尝试拖拽...")
            
            # 获取滑动轨道
            slider_track = slider.find_element(By.XPATH, '..')
            track_width = slider_track.size['width']
            slider_width = slider.size['width']
            
            # 计算需要滑动的距离
            move_distance = track_width - slider_width - 10
            
            # 模拟人类滑动行为
            action = ActionChains(self.driver)
            action.click_and_hold(slider)
            
            # 分段滑动，模拟真实用户行为
            current_pos = 0
            while current_pos < move_distance:
                # 随机移动距离
                move_step = random.randint(5, 15)
                if current_pos + move_step > move_distance:
                    move_step = move_distance - current_pos
                
                action.move_by_offset(move_step, random.randint(-2, 2))
                current_pos += move_step
                
                # 随机暂停
                time.sleep(random.uniform(0.05, 0.1))
            
            action.release()
            action.perform()
            
            # 等待验证结果
            time.sleep(2)
            return True
            
        except Exception as e:
            print(f"滑动验证码处理失败: {e}")
            return False
    
    def handle_captcha(self):
        """综合处理各种验证码"""
        try:
            # 先尝试处理滑动验证码
            if self.handle_slider_captcha():
                print("滑动验证码处理完成")
                return True
            
            # 检测图片验证码
            captcha_img = self.detect_captcha()
            if captcha_img:
                print("检测到图片验证码")
                captcha_text = self.solve_image_captcha(captcha_img)
                
                if captcha_text:
                    # 查找验证码输入框
                    captcha_input_selectors = [
                        'input[name*="captcha"]',
                        'input[name*="verify"]',
                        'input[placeholder*="验证码"]',
                        'input[placeholder*="captcha"]',
                        '#captcha',
                        '#verify-code',
                        '.captcha-input'
                    ]
                    
                    for selector in captcha_input_selectors:
                        try:
                            captcha_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                            self.human_like_typing(captcha_input, captcha_text)
                            print(f"已输入验证码: {captcha_text}")
                            return True
                        except NoSuchElementException:
                            continue
            
            return False
            
        except Exception as e:
            print(f"验证码处理失败: {e}")
            return False

    def navigate_to_url(self, url):
        """打开指定网址"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            self.driver.get(url)
            print(f"成功打开网址: {url}")
            time.sleep(2)
            return True
        except Exception as e:
            print(f"打开网址失败: {e}")
            return False
    
    def login(self, username, password, retry_count=3):
        """执行增强登录操作，包含验证码处理和重试机制"""
        for attempt in range(retry_count):
            try:
                print(f"开始第 {attempt + 1} 次登录尝试...")
                
                # 等待页面完全加载
                self.human_like_delay(2, 4)
                
                # 首先尝试找到登录链接或按钮
                if not self.click_login_link():
                    print("未找到登录入口")
                
                self.human_like_delay(1, 2)
                
                # 查找并填写用户名
                if not self.fill_username(username):
                    print(f"第 {attempt + 1} 次尝试：用户名输入失败")
                    continue
                
                self.human_like_delay(0.5, 1)
                
                # 查找并填写密码
                if not self.fill_password(password):
                    print(f"第 {attempt + 1} 次尝试：密码输入失败")
                    continue
                
                self.human_like_delay(0.5, 1)
                
                # 处理验证码
                self.handle_captcha()
                self.human_like_delay(1, 2)
                
                # 点击登录按钮
                if not self.click_login_button():
                    print(f"第 {attempt + 1} 次尝试：登录按钮点击失败")
                    continue
                
                # 等待登录处理和页面跳转
                self.human_like_delay(3, 5)
                
                # 检查登录状态
                login_success = self.check_login_success()
                if login_success:
                    print(f"登录成功！(尝试 {attempt + 1}/{retry_count})")
                    return True
                else:
                    print(f"第 {attempt + 1} 次登录失败，准备重试...")
                    # 刷新页面重试
                    if attempt < retry_count - 1:
                        self.driver.refresh()
                        self.human_like_delay(2, 3)
                
            except Exception as e:
                print(f"第 {attempt + 1} 次登录尝试出错: {e}")
                if attempt < retry_count - 1:
                    self.driver.refresh()
                    self.human_like_delay(2, 3)
        
        print(f"所有登录尝试均失败 ({retry_count} 次)")
        return False
    
    def click_login_link(self):
        """点击登录链接"""
        try:
            login_links = [
                'a[href*="login"]',
                'a:contains("登录")',
                'a:contains("登陆")', 
                'a:contains("Login")',
                '.login-link',
                '.login-btn',
                'button:contains("登录")',
                'button:contains("登陆")',
                'span:contains("登录")',
                'span:contains("登陆")'
            ]
            
            for selector in login_links:
                try:
                    if ':contains(' in selector:
                        text_content = selector.split('"')[1]
                        if selector.startswith('a:'):
                            xpath = f"//a[contains(text(), '{text_content}')]"
                        elif selector.startswith('button:'):
                            xpath = f"//button[contains(text(), '{text_content}')]"
                        elif selector.startswith('span:'):
                            xpath = f"//span[contains(text(), '{text_content}')]"
                        element = self.driver.find_element(By.XPATH, xpath)
                    else:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if element.is_displayed():
                        # 随机移动到元素再点击
                        self.action.move_to_element(element).perform()
                        self.human_like_delay(0.2, 0.5)
                        element.click()
                        print(f"已点击登录链接: {selector}")
                        return True
                except (NoSuchElementException, TimeoutException):
                    continue
            
            return True  # 如果没找到登录链接，可能已在登录页面
            
        except Exception as e:
            print(f"点击登录链接失败: {e}")
            return False
    
    def fill_username(self, username):
        """填写用户名"""
        try:
            username_selectors = [
                'input[type="text"]',
                'input[type="email"]', 
                'input[name*="user"]',
                'input[name*="account"]',
                'input[name*="login"]',
                'input[name*="phone"]',
                'input[name*="mobile"]',
                'input[id*="user"]',
                'input[id*="account"]',
                'input[id*="login"]',
                'input[id*="phone"]',
                'input[id*="mobile"]',
                'input[placeholder*="用户"]',
                'input[placeholder*="账号"]',
                'input[placeholder*="手机"]',
                'input[placeholder*="邮箱"]',
                '#username',
                '#user',
                '#account',
                '#email',
                '#phone',
                '#mobile'
            ]
            
            for selector in username_selectors:
                try:
                    username_element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    print(f"找到用户名输入框: {selector}")
                    
                    # 模拟鼠标移动和点击
                    self.action.move_to_element(username_element).perform()
                    self.human_like_delay(0.2, 0.5)
                    username_element.click()
                    
                    # 人性化输入
                    self.human_like_typing(username_element, username)
                    return True
                    
                except (TimeoutException, NoSuchElementException):
                    continue
            
            # 如果都找不到，尝试使用第一个text类型的input
            try:
                text_inputs = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="text"], input:not([type])')
                if text_inputs:
                    username_element = text_inputs[0]
                    print("使用第一个文本输入框作为用户名框")
                    self.action.move_to_element(username_element).perform()
                    self.human_like_delay(0.2, 0.5)
                    username_element.click()
                    self.human_like_typing(username_element, username)
                    return True
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            print(f"用户名输入失败: {e}")
            return False
    
    def fill_password(self, password):
        """填写密码"""
        try:
            password_selectors = [
                'input[type="password"]',
                'input[name*="pass"]',
                'input[name*="pwd"]',
                'input[id*="pass"]',
                'input[id*="pwd"]',
                'input[placeholder*="密码"]',
                '#password',
                '#pass',
                '#pwd'
            ]
            
            for selector in password_selectors:
                try:
                    password_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if password_element.is_displayed():
                        print(f"找到密码输入框: {selector}")
                        
                        # 模拟鼠标移动和点击
                        self.action.move_to_element(password_element).perform()
                        self.human_like_delay(0.2, 0.5)
                        password_element.click()
                        
                        # 人性化输入
                        self.human_like_typing(password_element, password)
                        return True
                        
                except NoSuchElementException:
                    continue
            
            return False
            
        except Exception as e:
            print(f"密码输入失败: {e}")
            return False
    
    def click_login_button(self):
        """点击登录按钮"""
        try:
            login_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:contains("登录")',
                'button:contains("登陆")',
                'button:contains("Login")',
                'button:contains("Sign in")',
                '.login-btn',
                '.btn-login',
                '#login',
                '#submit'
            ]
            
            for selector in login_selectors:
                try:
                    if ':contains(' in selector:
                        text_content = selector.split('"')[1]
                        xpath = f"//button[contains(text(), '{text_content}')]"
                        login_button = self.driver.find_element(By.XPATH, xpath)
                    else:
                        login_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if login_button.is_displayed() and login_button.is_enabled():
                        # 模拟鼠标移动和点击
                        self.action.move_to_element(login_button).perform()
                        self.human_like_delay(0.3, 0.7)
                        login_button.click()
                        print("已点击登录按钮")
                        return True
                        
                except NoSuchElementException:
                    continue
            
            # 如果找不到按钮，尝试按回车键
            try:
                password_element = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
                password_element.send_keys(Keys.RETURN)
                print("已按回车键提交登录")
                return True
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            print(f"登录按钮点击失败: {e}")
            return False
    
    def save_cookies(self, username, site_name="default"):
        """保存登录成功的Cookie"""
        try:
            cookies = self.driver.get_cookies()
            if cookies:
                cookie_dir = "cookies"
                if not os.path.exists(cookie_dir):
                    os.makedirs(cookie_dir)
                
                cookie_file = os.path.join(cookie_dir, f"{site_name}_{username}_cookies.json")
                with open(cookie_file, 'w', encoding='utf-8') as f:
                    json.dump(cookies, f, ensure_ascii=False, indent=2)
                
                print(f"已保存Cookie到: {cookie_file}")
                return True
        except Exception as e:
            print(f"保存Cookie失败: {e}")
        return False
    
    def load_cookies(self, username, site_name="default"):
        """加载保存的Cookie"""
        try:
            cookie_dir = "cookies"
            cookie_file = os.path.join(cookie_dir, f"{site_name}_{username}_cookies.json")
            
            if os.path.exists(cookie_file):
                with open(cookie_file, 'r', encoding='utf-8') as f:
                    cookies = json.load(f)
                
                for cookie in cookies:
                    # 移除可能导致问题的domain字段
                    if 'domain' in cookie and cookie['domain'].startswith('.'):
                        cookie['domain'] = cookie['domain'][1:]
                    
                    try:
                        self.driver.add_cookie(cookie)
                    except Exception as e:
                        print(f"添加Cookie失败: {e}")
                        continue
                
                print(f"已加载Cookie: {cookie_file}")
                return True
        except Exception as e:
            print(f"加载Cookie失败: {e}")
        return False
    
    def try_login_with_cookies(self, username, url, site_name="default"):
        """尝试使用Cookie直接登录"""
        try:
            # 先访问网站主页
            self.driver.get(url)
            self.human_like_delay(1, 2)
            
            # 加载Cookie
            if self.load_cookies(username, site_name):
                # 刷新页面以应用Cookie
                self.driver.refresh()
                self.human_like_delay(2, 3)
                
                # 检查是否已经登录
                if self.check_login_success():
                    print(f"使用Cookie登录成功: {username}")
                    return True
            
            return False
            
        except Exception as e:
            print(f"Cookie登录尝试失败: {e}")
            return False
    
    def get_site_name_from_url(self, url):
        """从URL中提取站点名称"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # 移除www前缀
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # 提取主域名
            parts = domain.split('.')
            if len(parts) >= 2:
                return parts[-2]  # 返回主域名部分
            
            return domain
            
        except Exception as e:
            print(f"提取站点名称失败: {e}")
            return "default"
    
    def check_login_success(self):
        """检查登录是否成功"""
        try:
            # 检查当前URL是否发生变化（通常登录成功会跳转）
            current_url = self.driver.current_url
            
            # 检查页面是否包含登录失败的关键词
            page_text = self.driver.page_source.lower()
            failure_keywords = ['error', '错误', '失败', 'failed', 'invalid', '密码错误', '用户名错误', '登录失败']
            
            for keyword in failure_keywords:
                if keyword in page_text:
                    return False
            
            # 检查是否还存在登录表单（如果还存在说明登录可能失败）
            try:
                login_form = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
                # 如果还能找到密码框，可能登录失败
                return False
            except NoSuchElementException:
                # 找不到密码框，可能登录成功
                pass
            
            # 检查是否有成功登录的标识
            success_indicators = ['dashboard', 'home', 'main', 'index', 'welcome', '欢迎', '主页']
            for indicator in success_indicators:
                if indicator in current_url.lower() or indicator in page_text:
                    return True
            
            # 如果URL发生了变化且没有错误信息，认为登录成功
            return 'login' not in current_url.lower()
            
        except Exception as e:
            print(f"检查登录状态失败: {e}")
            return False
    
    def update_config_excel(self, config_path, index, login_status, login_time):
        """更新配置表Excel文件"""
        try:
            df = pd.read_excel(config_path)
            
            # 确保C列和D列存在
            if len(df.columns) < 3:
                # 添加缺失的列
                while len(df.columns) < 4:
                    df[f'Column_{len(df.columns)}'] = ''
            
            # 更新C列（登录状态）
            df.iloc[index, 2] = '登录成功' if login_status else '登录失败'
            
            # 更新D列（登录时间）
            df.iloc[index, 3] = login_time
            
            # 保存文件
            df.to_excel(config_path, index=False)
            print(f"已更新配置文件: {config_path}")
            
        except Exception as e:
            print(f"更新配置文件失败: {e}")
    
    def run(self, folder_path):
        """增强版主执行函数，集成Cookie管理和智能重试"""
        try:
            # 读取网址文件
            urls_df, urls_file = self.read_urls_excel(folder_path)
            print(f"读取到 {len(urls_df)} 个网址")
            
            # 读取配置文件
            config_df, config_file = self.read_config_excel(folder_path)
            print(f"读取到 {len(config_df)} 个账号配置")
            
            # 获取网址（假设在第一列）
            urls = urls_df.iloc[:, 0].dropna().tolist()
            
            # 处理每个账号
            for index, row in config_df.iterrows():
                try:
                    # 获取账号密码（假设在前两列）
                    username = str(row.iloc[0]) if pd.notna(row.iloc[0]) else ""
                    password = str(row.iloc[1]) if pd.notna(row.iloc[1]) else ""
                    
                    if not username or not password:
                        print(f"第 {index+1} 行账号密码为空，跳过")
                        continue
                    
                    print(f"\n{'='*50}")
                    print(f"处理第 {index+1} 个账号: {username}")
                    print(f"{'='*50}")
                    
                    login_success = False
                    
                    # 选择第一个网址进行登录
                    if urls:
                        url = urls[0]
                        site_name = self.get_site_name_from_url(url)
                        print(f"目标网站: {url} (识别为: {site_name})")
                        
                        # 打开网址
                        if self.navigate_to_url(url):
                            # 步骤1: 先尝试使用Cookie登录
                            print("\n[步骤1] 尝试使用保存的Cookie登录...")
                            if self.try_login_with_cookies(username, url, site_name):
                                login_success = True
                                print("✅ Cookie登录成功！")
                            else:
                                print("❌ Cookie登录失败，开始账号密码登录")
                                
                                # 步骤2: 账号密码登录（包含验证码处理和重试机制）
                                print("\n[步骤2] 执行账号密码登录...")
                                retry_count = self.config.get('settings', {}).get('retry_count', 3)
                                if self.login(username, password, retry_count):
                                    # 登录成功后检查状态
                                    if self.check_login_success():
                                        login_success = True
                                        print("✅ 账号密码登录成功！")
                                        
                                        # 保存Cookie供下次使用
                                        self.save_cookies(username, site_name)
                                    else:
                                        print("❌ 登录验证失败")
                                else:
                                    print("❌ 账号密码登录失败")
                        else:
                            print(f"❌ 无法打开网址 {url}")
                    
                    # 记录结果
                    login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self.update_config_excel(config_file, index, login_success, login_time)
                    
                    status_emoji = "✅" if login_success else "❌"
                    status_text = "成功" if login_success else "失败"
                    print(f"\n{status_emoji} 最终结果: 账号 {username} 登录{status_text}")
                    
                    # 智能延迟：成功后稍作休息，失败后等待更长时间
                    delay_config = self.config.get('settings', {}).get('delay_between_accounts', 3)
                    if login_success:
                        delay_time = random.uniform(delay_config, delay_config * 1.5)
                    else:
                        delay_time = random.uniform(delay_config * 1.5, delay_config * 2)
                    
                    print(f"等待 {delay_time:.1f}s 后处理下一个账号...")
                    time.sleep(delay_time)
                    
                except Exception as e:
                    print(f"❌ 处理第 {index+1} 个账号时出错: {e}")
                    login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self.update_config_excel(config_file, index, False, login_time)
                    continue
            
            print(f"\n{'='*50}")
            print("🎉 所有账号处理完成!")
            print(f"{'='*50}")
            
        except Exception as e:
            print(f"❌ 程序执行失败: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                print("🔒 浏览器已安全关闭")

if __name__ == "__main__":
    # 设置文件夹路径（当前目录）
    folder_path = "."
    
    # 创建自动登录实例并运行
    auto_login = AutoLogin()
    auto_login.run(folder_path)