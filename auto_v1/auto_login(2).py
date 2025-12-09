import pandas as pd
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
import glob

class AutoLogin:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.setup_chrome()
    
    def setup_chrome(self):
        """设置Chrome浏览器"""
        chrome_options = Options()
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 10)
            print("Chrome浏览器启动成功")
        except Exception as e:
            print(f"Chrome浏览器启动失败: {e}")
            raise
    
    def read_urls_excel(self, folder_path):
        """读取文件夹中的网址Excel文件"""
        try:
            excel_files = glob.glob(os.path.join(folder_path, "*.xlsx"))
            excel_files.extend(glob.glob(os.path.join(folder_path, "*.xls")))
            
            if not excel_files:
                raise FileNotFoundError("文件夹中没有找到Excel文件")
            
            # 查找包含网址的文件
            for file_path in excel_files:
                try:
                    df = pd.read_excel(file_path)
                    # 检查是否包含网址列
                    if any('网址' in str(col) or 'url' in str(col).lower() or 'URL' in str(col) for col in df.columns):
                        print(f"找到网址文件: {file_path}")
                        return df, file_path
                except Exception as e:
                    print(f"读取文件 {file_path} 失败: {e}")
                    continue
            
            # 如果没有找到明确的网址列，使用第一个Excel文件
            first_file = excel_files[0]
            df = pd.read_excel(first_file)
            print(f"使用文件: {first_file}")
            return df, first_file
            
        except Exception as e:
            print(f"读取网址Excel文件失败: {e}")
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
    
    def login(self, username, password):
        """执行登录操作"""
        try:
            # 等待页面完全加载
            time.sleep(3)
            
            # 首先尝试找到登录链接或按钮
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
            
            # 尝试点击登录链接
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
                    
                    element.click()
                    print(f"已点击登录链接: {selector}")
                    time.sleep(2)
                    break
                except (NoSuchElementException, TimeoutException):
                    continue
            
            # 常见的用户名输入框选择器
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
            
            # 常见的密码输入框选择器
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
            
            # 输出当前页面信息用于调试
            print(f"当前页面URL: {self.driver.current_url}")
            print(f"页面标题: {self.driver.title}")
            
            # 查找所有input元素进行调试
            all_inputs = self.driver.find_elements(By.TAG_NAME, 'input')
            print(f"页面共找到 {len(all_inputs)} 个input元素")
            
            for i, inp in enumerate(all_inputs[:10]):  # 只显示前10个
                try:
                    input_type = inp.get_attribute('type') or 'text'
                    input_name = inp.get_attribute('name') or ''
                    input_id = inp.get_attribute('id') or ''
                    input_placeholder = inp.get_attribute('placeholder') or ''
                    print(f"Input {i+1}: type={input_type}, name={input_name}, id={input_id}, placeholder={input_placeholder}")
                except:
                    pass
            
            # 查找用户名输入框
            username_element = None
            for selector in username_selectors:
                try:
                    username_element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    print(f"找到用户名输入框: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not username_element:
                print("未找到用户名输入框，尝试使用第一个text类型的input")
                try:
                    text_inputs = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="text"], input:not([type])')
                    if text_inputs:
                        username_element = text_inputs[0]
                        print("使用第一个文本输入框作为用户名框")
                except:
                    pass
            
            if not username_element:
                print("仍未找到用户名输入框")
                return False
            
            # 查找密码输入框
            password_element = None
            for selector in password_selectors:
                try:
                    password_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"找到密码输入框: {selector}")
                    break
                except NoSuchElementException:
                    continue
            
            if not password_element:
                print("未找到密码输入框")
                return False
            
            # 输入账号密码
            username_element.clear()
            username_element.send_keys(username)
            time.sleep(0.5)
            
            password_element.clear()
            password_element.send_keys(password)
            time.sleep(0.5)
            
            # 查找登录按钮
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
            
            login_button = None
            for selector in login_selectors:
                try:
                    if ':contains(' in selector:
                        # 使用XPath处理包含文本的选择器
                        text_content = selector.split('"')[1]
                        xpath = f"//button[contains(text(), '{text_content}')]"
                        login_button = self.driver.find_element(By.XPATH, xpath)
                    else:
                        login_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if login_button:
                login_button.click()
                print("已点击登录按钮")
            else:
                # 如果找不到按钮，尝试按回车键
                from selenium.webdriver.common.keys import Keys
                password_element.send_keys(Keys.RETURN)
                print("已按回车键提交登录")
            
            time.sleep(3)  # 等待登录处理
            return True
            
        except Exception as e:
            print(f"登录操作失败: {e}")
            return False
    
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
        """主执行函数"""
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
                    
                    print(f"\n处理第 {index+1} 个账号: {username}")
                    
                    # 选择第一个网址进行登录
                    if urls:
                        url = urls[0]
                        print(f"使用网址: {url}")
                        
                        # 打开网址
                        if self.navigate_to_url(url):
                            # 执行登录
                            if self.login(username, password):
                                # 检查登录状态
                                login_success = self.check_login_success()
                                login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                
                                # 更新配置文件
                                self.update_config_excel(config_file, index, login_success, login_time)
                                
                                status = "成功" if login_success else "失败"
                                print(f"账号 {username} 登录{status}")
                            else:
                                # 登录操作失败
                                login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                self.update_config_excel(config_file, index, False, login_time)
                                print(f"账号 {username} 登录操作失败")
                        else:
                            print(f"无法打开网址 {url}")
                    
                    # 等待一段时间再处理下一个账号
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"处理第 {index+1} 个账号时出错: {e}")
                    continue
            
            print("\n所有账号处理完成")
            
        except Exception as e:
            print(f"程序执行失败: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                print("浏览器已关闭")

if __name__ == "__main__":
    # 设置文件夹路径（当前目录）
    folder_path = "."
    
    # 创建自动登录实例并运行
    auto_login = AutoLogin()
    auto_login.run(folder_path)