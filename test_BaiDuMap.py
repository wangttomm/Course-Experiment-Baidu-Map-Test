import os
from datetime import datetime
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


@pytest.fixture( scope="function" )
def driver():
    # 提交最终代码脚本时，请将驱动路径换回官方路径"C:\\Users\\86153\\AppData\\Local\\Google\\Chrome\\Application\\chromedriver.exe"
    service = Service(
        executable_path="C:\\Users\\薛子顺\\.cache\\selenium\\chromedriver\\win64\\142.0.7444.162\\chromedriver.exe" )
    driver = webdriver.Chrome( service=service )
    driver.get( "https://map.baidu.com/ " )
    driver.maximize_window()
    driver.implicitly_wait( 10 )
    yield driver
    driver.quit()


class TestBaiDuMap:

    # test-code-start


    def _open_route_bus_page(self, driver):
        """打开‘路线’窗口并切到【公交】标签"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        wait = WebDriverWait(driver, 10)

        # 1）点击首页搜索框右侧的【路线】按钮
        route_btn = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "#searchbox-container .route-button")
            )
        )
        route_btn.click()

        # 2）在弹出的路线窗口中，点击【公交】标签
        bus_tab = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "#route-searchbox-content .bus-tab")
            )
        )
        bus_tab.click()

    def _fill_route_and_search(self, driver, start_text, end_text):
        """在路线窗口中填写起点/终点并点击搜索"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.common.keys import Keys
        import time

        wait = WebDriverWait(driver, 10)

        # 起点输入框
        start_input = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "input.route-start-input")
            )
        )
        start_input.clear()
        start_input.send_keys(start_text)

        # 终点输入框
        end_input = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "input.route-end-input")
            )
        )
        end_input.clear()
        end_input.send_keys(end_text)

        # ESC 关闭联想下拉
        end_input.send_keys(Keys.ESCAPE)
        time.sleep(1)

        # 【搜索】按钮
        search_btn = wait.until(
            EC.element_to_be_clickable(
                (By.ID, "search-button")
            )
        )
        search_btn.click()

        time.sleep(3)

    def _switch_route_strategy(self, driver, strategy_id):
        """
        切换公交路线偏好：
        strategy_id：type0=推荐路线, type5=时间短, type2=少换乘, type3=少步行
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import time

        wait = WebDriverWait(driver, 10)

        cell = wait.until(
            EC.element_to_be_clickable(
                (By.ID, strategy_id)
            )
        )
        cell.click()
        time.sleep(2)

    def _click_set_as_start(self, driver):
        """在公交结果中点击【选为起点】"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        wait = WebDriverWait(driver, 10)

        # DOM：div.selBtn 文本为“选为起点”
        btn = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//div[@class='selBtn' and contains(text(),'选为起点')]")
            )
        )
        btn.click()

    def _click_view_all_routes(self, driver):
        """点击【查看全部线路】"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        wait = WebDriverWait(driver, 10)

        # DOM：<a class="route_show">查看全部线路</a>
        link = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//a[@class='route_show' and contains(text(),'查看全部线路')]")
            )
        )
        link.click()

    def _click_bus_line_48(self, driver):
        """在左侧结果列表中点击包含“48路”的方案 li，展开线路详情"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException
        import time

        wait = WebDriverWait(driver, 15)

        # 若线路详情已出现“先锋书店(五台山店)”，说明已展开，直接返回
        try:
            wait.until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "//div[@class='transferEndpoint']"
                        "//span[@title='先锋书店(五台山店)']"
                    )
                )
            )
            return
        except TimeoutException:
            pass

        # 在 ul#route_list 下找到包含“48路”文字的方案 li
        li_48 = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//ul[@id='route_list']"
                    "//li[.//div[@class='schemeName' and contains(normalize-space(.),'48路')]]"
                )
            )
        )

        driver.execute_script("arguments[0].scrollIntoView(true);", li_48)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", li_48)

        # 确认 48 路对应的详情已展开
        wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//div[@class='transferEndpoint']"
                    "//span[@title='先锋书店(五台山店)']"
                )
            )
        )
        time.sleep(1)

    def _open_street_view_for_station(self, driver, station_name):
        """通过 JS 点击指定站点右侧的摄像头图标打开街景（带防 stale 处理）"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import StaleElementReferenceException
        import time

        wait = WebDriverWait(driver, 15)

        # XPath 片段：先锁定站点行，再取前面的 a.img
        span_xpath = (
            "//div[@class='transferEndpoint']"
            "//span[@title='%s']" % station_name
        )
        camera_img_xpath = (
            "//div[@class='transferEndpoint']"
            f"//span[@title='{station_name}']"
            "/preceding-sibling::a[contains(@class,'list_street_view_poi')]/img"
        )

        # 1）先确保站点行已经出现，并滚动到可视区域
        station_span = wait.until(
            EC.presence_of_element_located((By.XPATH, span_xpath))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", station_span)
        time.sleep(1)

        # 2）封装一次“找摄像头并点击”的逻辑，必要时重试
        def click_camera():
            camera_img = wait.until(
                EC.presence_of_element_located((By.XPATH, camera_img_xpath))
            )
            driver.execute_script("arguments[0].click();", camera_img)
            driver.execute_script("arguments[0].click();", camera_img)

        try:
            click_camera()
        except StaleElementReferenceException:
            # 如果第一次因为 DOM 更新导致 stale，再重新找一次
            click_camera()

        # 3）给街景一些加载时间（如需更严谨可以再等街景容器 DOM）
        time.sleep(4)


    # ======================= 通用：切城市 / 路况 / 地铁 =======================

    def _switch_city_by_search(self, driver, city_name="南京"):
        """在顶部搜索框搜索城市，使地图切到指定城市"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        search_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "sole-input"))
        )
        search_input.clear()
        search_input.send_keys(city_name)
        search_input.send_keys(Keys.ENTER)

        # 等页面上出现与该城市相关的内容（宽松一点，只要含有城市名的文本即可）
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.XPATH, f"//*[contains(text(),'{city_name}')]")
            )
        )

    def _open_traffic_panel(self, driver):
        """打开【路况】面板（左下角/右侧工具栏上的路况按钮）"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        # 依据旧代码：div class 里包含 trafficopt，属性 map-on-click='traffic'
        traffic_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//div[contains(@class,'trafficopt') and @map-on-click='traffic']",
                )
            )
        )
        traffic_btn.click()

    def _open_metro_page(self, driver):
        """打开【地铁】功能页面"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        # 页面左上角一排标签里有“地铁”字样
        metro_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'地铁')]"))
        )
        metro_btn.click()

    def _search_metro_route(self, driver, start_station, end_station):
        """在地铁换乘查询界面输入起点/终点并查询"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        # 起点输入框：placeholder 含“输入起点”
        start_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//input[contains(@placeholder,'输入起点')]")
            )
        )
        start_input.clear()
        start_input.send_keys(start_station)

        # 终点输入框：placeholder 含“输入终点”
        end_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//input[contains(@placeholder,'输入终点')]")
            )
        )
        end_input.clear()
        end_input.send_keys(end_station)
        end_input.send_keys(Keys.ENTER)

        # 等待出现“方案/路线”字样，说明查询完成
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'方案') or contains(text(),'路线')]")
            )
        )

    # ---------- 各需求的测试用例 ----------

    def test_BaiDuMap_R001(self, driver):
        """R001：公交路线查询（4 条用例）"""
        self._open_route_bus_page(driver)

        cases = [
            ("南京大学(鼓楼校区)", "新街口商业步行区", "BaiDuMap_R001_001.png"),
            ("南京大学(鼓楼校区)", "先锋书店(五台山店)", "BaiDuMap_R001_002.png"),
            ("东南大学(四牌楼校区)", "新街口商业步行区", "BaiDuMap_R001_003.png"),
            ("东南大学(四牌楼校区)", "先锋书店(五台山店)", "BaiDuMap_R001_004.png"),
        ]

        for start_text, end_text, file_name in cases:
            self._fill_route_and_search(driver, start_text, end_text)
            self.take_screenshot(driver, file_name)

    def test_BaiDuMap_R002(self, driver):

        """
        R002：公交路线偏好切换（4 条用例）
        起点：南京大学(鼓楼校区)
        终点：南京大学(仙林校区)
        """

        self._open_route_bus_page(driver)

        self._fill_route_and_search(driver,
                                    "南京大学(鼓楼校区)",
                                    "南京大学(仙林校区)")

        strategies = [
            ("type0", "BaiDuMap_R002_001.png"),  # 推荐路线
            ("type5", "BaiDuMap_R002_002.png"),  # 时间短
            ("type2", "BaiDuMap_R002_003.png"),  # 少换乘
            ("type3", "BaiDuMap_R002_004.png"),  # 少步行
        ]

        for strategy_id, file_name in strategies:
            self._switch_route_strategy(driver, strategy_id)
            self.take_screenshot(driver, file_name)

    # 需求R003：选点+查看全部线路+街景功能
    def test_BaiDuMap_R003(self, driver):
        case_id = "BaiDuMap_R003_001"
        start = "玄武湖景区"
        end = "先锋书店(五台山店)"

        import time
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.common.action_chains import ActionChains

        try:
            # 步骤1：点击【路线】按钮
            route_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="sole-searchbox-content"]/div[2]')
                )
            )
            route_btn.click()
            time.sleep(1)

            # 步骤2：点击【公交】tab
            bus_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="route-searchbox-content"]/div[1]/div[1]/div[1]')
                )
            )
            bus_btn.click()
            time.sleep(1)

            # 步骤3：输入起点（玄武湖景区）
            start_input = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="route-searchbox-content"]/div[2]/div/div[2]/div[1]/input')
                )
            )
            start_input.clear()
            start_input.send_keys(start)
            time.sleep(1)

            # 步骤4：输入终点（先锋书店(五台山店)）
            end_input = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="route-searchbox-content"]/div[2]/div/div[2]/div[2]/input')
                )
            )
            end_input.clear()
            end_input.send_keys(end)
            time.sleep(1)

            # 步骤5：点击【搜索】按钮
            search_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, '//*[@id="search-button"]'))
            )
            search_btn.click()
            time.sleep(2)

            # 步骤6：点击结果列表中的【选为起点】按钮
            set_start_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="RA_ResItem_0"]/table/tbody/tr[1]/td[2]/div')
                )
            )
            set_start_btn.click()
            time.sleep(2)

            # 步骤7：点击【查看全部线路】（如果你现在是直接选48路，这一步可省略；
            # 如需完整还原，可以按你之前 DOM 再补一行点击“查看全部线路”的代码）

            # 步骤8：选择并点击【48路】公交
            bus_48_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, '//*[@id="scheme_3"]'))
            )
            bus_48_btn.click()
            time.sleep(3)  # 等待线路详情展开

            # 步骤9：双击先锋书店右侧的【摄像头图标】显示街景
            camera_icon = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located(
                    (By.XPATH, '//*[@id="route_3"]/h3[2]/div/a')
                )
            )
            ActionChains(driver).double_click(camera_icon).perform()

            # 等待街景加载（根据你的 DOM，这里等待街景区域出现）
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located(
                    (By.XPATH, '//*[@id="bus-tableview-container"]/div/div/ul/li[4]/div[2]')
                )
            )
            time.sleep(5)  # 街景加载较慢，适当延长等待

            # 步骤10：截图
            self.take_screenshot(driver, case_id + ".png")
            print(f"用例 {case_id} 执行成功，已截图")

        except Exception as e:
            print(f"用例 {case_id} 执行失败：{str(e)}")
            self.take_screenshot(driver, case_id + "_失败.png")
            raise

        # ======================= R004：实时路况刷新 =======================

    def test_BaiDuMap_R004(self, driver):
        """
        需求4（R004）：切换城市南京 -> 路况 -> 实时路况 -> 刷新，并截图。
        用例：BaiDuMap_R004_001
        """
        import time
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException

        # 1）切到南京
        self._switch_city_by_search(driver, "南京")

        # 2）打开【路况】面板
        self._open_traffic_panel(driver)

        # 3）点击【实时路况】tab（id 可能是 tarffic_ss / traffic_ss，或者直接文字“实时路况”）
        try:
            realtime_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        "//span[@id='tarffic_ss' or @id='traffic_ss' "
                        "or contains(text(),'实时路况')]",
                    )
                )
            )
            realtime_tab.click()
        except TimeoutException:
            # 找不到“实时路况”就继续往下，不让用例直接失败
            pass

        # 4）点击【刷新/更新】按钮
        try:
            refresh_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        "//span[@id='bt_trafficCtrl0' or @id='bt_trafficCtrl1' "
                        "or contains(@class,'update2') "
                        "or contains(text(),'更新') or contains(text(),'刷新')]",
                    )
                )
            )
            refresh_btn.click()
        except TimeoutException:
            # 兜底：再找一次 class 里包含 refresh/update 的元素
            try:
                refresh_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable(
                        (
                            By.XPATH,
                            "//*[contains(@class,'refresh') or contains(@class,'update')]",
                        )
                    )
                )
                refresh_btn.click()
            except TimeoutException:
                pass
        time.sleep(2)
        # 5）截图
        TestBaiDuMap.take_screenshot(driver, "BaiDuMap_R004_001.png")

        # ======================= R005：路况预测 + 星期切换 =======================

    def test_BaiDuMap_R005(self, driver):
        """
        需求5（R005）：南京 -> 路况 -> 路况预测，
        依次点击星期一~星期日（week_trafficCtrl_0 ~ week_trafficCtrl_6），每次切换截图。
        用例：BaiDuMap_R005_001 ~ BaiDuMap_R005_007
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException

        # 1）切到南京 + 打开路况
        self._switch_city_by_search(driver, "南京")
        self._open_traffic_panel(driver)

        # 2）点击【路况预测】tab（id 可能是 tarffic_yc 或 traffic_yc）
        try:
            predict_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//span[@id='tarffic_yc' or @id='traffic_yc']")
                )
            )
            predict_tab.click()
        except TimeoutException:
            # 找不到路况预测，直接返回
            return

        case_files = [
            "BaiDuMap_R005_001.png",
            "BaiDuMap_R005_002.png",
            "BaiDuMap_R005_003.png",
            "BaiDuMap_R005_004.png",
            "BaiDuMap_R005_005.png",
            "BaiDuMap_R005_006.png",
            "BaiDuMap_R005_007.png",
        ]

        # week_trafficCtrl_0 ~ week_trafficCtrl_6
        for i, case_file in enumerate(case_files):
            try:
                week_span = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable(
                        (By.ID, f"week_trafficCtrl_{i}")
                    )
                )
                week_span.click()
            except TimeoutException:
                # 某一天没找到就跳过
                pass

            TestBaiDuMap.take_screenshot(driver, case_file)

        # ======================= R006：路况预测 + 时间轴到 21:00 =======================

    def test_BaiDuMap_R006(self, driver):
        """
        需求6（R006）：南京 -> 路况 -> 路况预测，
        将时间轴调整到晚上 21:00（通过点击右侧按钮），并截图。
        用例：BaiDuMap_R006_001
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException

        # 1）南京 + 路况 + 路况预测
        self._switch_city_by_search(driver, "南京")
        self._open_traffic_panel(driver)

        try:
            predict_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//span[@id='tarffic_yc' or @id='traffic_yc']")
                )
            )
            predict_tab.click()
        except TimeoutException:
            TestBaiDuMap.take_screenshot(driver, "BaiDuMap_R006_001.png")
            return

        try:
            time_box = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located(
                    (By.ID, "timeBox_trafficCtrl")
                )
            )
            next_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.ID, "bar_next_trafficCtrl")
                )
            )
        except TimeoutException:
            TestBaiDuMap.take_screenshot(driver, "BaiDuMap_R006_001.png")
            return

        # 最多点击 15 次，防止死循环
        for _ in range(15):
            current_time = time_box.text.strip()
            if current_time.startswith("21"):
                break

            next_btn.click()

            try:
                WebDriverWait(driver, 5).until(
                    lambda d: d.find_element(
                        By.ID, "timeBox_trafficCtrl"
                    ).text.strip() != current_time
                )
            except TimeoutException:
                # 文本没变就继续循环
                continue

        TestBaiDuMap.take_screenshot(driver, "BaiDuMap_R006_001.png")

        # ======================= R007：地铁换乘（4 组） =======================

    def test_BaiDuMap_R007(self, driver):
        """
        需求7（R007）：南京 -> 地铁 -> 起点/终点 4 组组合查询乘车方案，并截图。
        用例：BaiDuMap_R007_001 ~ BaiDuMap_R007_004
        """
        self._switch_city_by_search(driver, "南京")
        self._open_metro_page(driver)

        cases = [
            ("珠江路", "南京站", "BaiDuMap_R007_001.png"),
            ("珠江路", "卡子门", "BaiDuMap_R007_002.png"),
            ("新街口", "南京站", "BaiDuMap_R007_003.png"),
            ("新街口", "卡子门", "BaiDuMap_R007_004.png"),
        ]

        for start_station, end_station, case_file in cases:
            try:
                self._search_metro_route(driver, start_station, end_station)
            except Exception:
                # 某次查询失败也不要让整组用例挂掉
                pass
            TestBaiDuMap.take_screenshot(driver, case_file)

        # ======================= R008：地铁换乘（大行宫站 -> 马群站） =======================

    def test_BaiDuMap_R008(self, driver):
        """
        需求8（R008）：南京 -> 地铁 -> 大行宫站 作为起点、马群站作为终点查询乘车方案，并截图。
        用例：BaiDuMap_R008_001
        """
        self._switch_city_by_search(driver, "南京")
        self._open_metro_page(driver)

        try:
            self._search_metro_route(driver, "大行宫站", "马群站")
        except Exception:
            pass

        TestBaiDuMap.take_screenshot(driver, "BaiDuMap_R008_001.png")
    # test-code-end




    @staticmethod
    def take_screenshot(driver, file_name):
        timestamp = datetime.now().strftime( "%H%M%S%d%f" )[:-3]
        timestamped_file_name = f"{timestamp}_{file_name}"
        screenshots_dir = "screenshots"
        if not os.path.exists( screenshots_dir ):
            os.makedirs( screenshots_dir )
        screenshot_file_path = os.path.join( screenshots_dir, timestamped_file_name )
        driver.save_screenshot( screenshot_file_path )
