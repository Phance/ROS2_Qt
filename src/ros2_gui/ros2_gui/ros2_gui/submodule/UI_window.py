from PyQt5.QtWidgets import QMainWindow, QWidget, QTextBrowser, QPushButton, QLabel, QGroupBox, QVBoxLayout, QComboBox
from PyQt5.QtCore import QRect, Qt
from PyQt5 import QtCore

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.setFixedSize(1200, 700)
        MainWindow.setStyleSheet("background-color: #2e2e2e;")

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        MainWindow.setCentralWidget(self.centralwidget)

        # Buttons Frame
        self.buttons_frame = QWidget(self.centralwidget)
        self.buttons_frame.setGeometry(QRect(10, 10, 1180, 50))
        self.buttons_frame.setStyleSheet("background-color: #3a3a3a; border-radius: 5px;")

        self.camera_led = QLabel(self.buttons_frame)
        self.camera_led.setGeometry(QRect(10, 10, 30, 30))
        self.camera_led.setStyleSheet("background-color: red; border-radius: 15px;")

        self.detection_led = QLabel(self.buttons_frame)
        self.detection_led.setGeometry(QRect(50, 10, 30, 30))
        self.detection_led.setStyleSheet("background-color: red; border-radius: 15px;")

        self.robot_comm_led = QLabel(self.buttons_frame)
        self.robot_comm_led.setGeometry(QRect(90, 10, 30, 30))
        self.robot_comm_led.setStyleSheet("background-color: red; border-radius: 15px;")

        self.robot_start_led = QLabel(self.buttons_frame)
        self.robot_start_led.setGeometry(QRect(130, 10, 30, 30))
        self.robot_start_led.setStyleSheet("background-color: red; border-radius: 15px;")

        self.open_folder_button = QPushButton("打开结果文件夹", self.buttons_frame)
        self.open_folder_button.setGeometry(QRect(170, 10, 150, 30))
        self.open_folder_button.setStyleSheet("background-color: #4a4a4a; color: white; border-radius: 5px;")

        self.start_camera_button = QPushButton("启动相机", self.buttons_frame)
        self.start_camera_button.setGeometry(QRect(330, 10, 100, 30))
        self.start_camera_button.setStyleSheet("background-color: #4a4a4a; color: white; border-radius: 5px;")
        self.start_camera_button.setCheckable(True)

        self.detection_type_combo = QComboBox(self.buttons_frame)
        self.detection_type_combo.setGeometry(QRect(440, 10, 150, 30))
        self.detection_type_combo.addItems(["PCB缺陷", "电子元件", "焊接"])
        self.detection_type_combo.setStyleSheet("background-color: #4a4a4a; color: white;")

        self.start_detection_button = QPushButton("启动检测", self.buttons_frame)
        self.start_detection_button.setGeometry(QRect(600, 10, 100, 30))
        self.start_detection_button.setStyleSheet("background-color: #4a4a4a; color: white; border-radius: 5px;")
        self.start_detection_button.setCheckable(True)

        self.robot_comm_button = QPushButton("机器人通信", self.buttons_frame)
        self.robot_comm_button.setGeometry(QRect(710, 10, 100, 30))
        self.robot_comm_button.setStyleSheet("background-color: #4a4a4a; color: white; border-radius: 5px;")
        self.robot_comm_button.setCheckable(True)

        self.robot_start_button = QPushButton("机器人启动", self.buttons_frame)
        self.robot_start_button.setGeometry(QRect(820, 10, 100, 30))
        self.robot_start_button.setStyleSheet("background-color: #4a4a4a; color: white; border-radius: 5px;")
        self.robot_start_button.setCheckable(True)

        self.alert_label = QLabel("无报警", self.buttons_frame)
        self.alert_label.setGeometry(QRect(930, 10, 240, 30))
        self.alert_label.setStyleSheet("color: white; font-size: 14px;")

        # Image Frame  
        self.image_frame = QWidget(self.centralwidget)
        self.image_frame.setGeometry(QRect(10, 70, 800, 500))
        self.image_frame.setStyleSheet("background-color: #3a3a3a; border-radius: 5px;")

        self.camera_label = QLabel(self.image_frame)
        self.camera_label.setGeometry(QRect(10, 320, 780, 180))
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("background-color: black;")
        self.camera_label.setObjectName("camera_label")

        self.image_label = QLabel(self.image_frame)
        self.image_label.setGeometry(QRect(10, 10, 780, 300))
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: black;")
        self.image_label.setObjectName("image_label")

        # Right Panel
        self.right_panel = QWidget(self.centralwidget)
        self.right_panel.setGeometry(QRect(820, 70, 370, 500))
        self.right_panel.setStyleSheet("background-color: #3a3a3a; border-radius: 5px;")
        layout = QVBoxLayout(self.right_panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Alarm Information
        self.alert_group = QGroupBox("报警信息", self.right_panel)
        self.alert_group.setStyleSheet("color: white; font-size: 14px;")
        alert_layout = QVBoxLayout(self.alert_group)
        alert_layout.setContentsMargins(0, 20, 0, 0)
        self.alert_browser = QTextBrowser(self.alert_group)
        self.alert_browser.setStyleSheet("background-color: #2e2e2e; color: green; border: none;")
        alert_layout.addWidget(self.alert_browser)
        layout.addWidget(self.alert_group)

        # Detection Results
        self.results_group = QGroupBox("检测结果", self.right_panel)
        self.results_group.setStyleSheet("color: white; font-size: 14px;")
        results_layout = QVBoxLayout(self.results_group)
        results_layout.setContentsMargins(0, 20, 0, 0)
        self.detection_results_browser = QTextBrowser(self.results_group)
        self.detection_results_browser.setStyleSheet("background-color: #2e2e2e; color: green; border: none;")
        results_layout.addWidget(self.detection_results_browser)
        layout.addWidget(self.results_group)

        # Saved Images
        self.images_group = QGroupBox("保存图像", self.right_panel)
        self.images_group.setStyleSheet("color: white; font-size: 14px;")
        images_layout = QVBoxLayout(self.images_group)
        images_layout.setContentsMargins(0, 20, 0, 0)
        self.saved_images_browser = QTextBrowser(self.images_group)
        self.saved_images_browser.setStyleSheet("background-color: #2e2e2e; color: green; border: none;")
        images_layout.addWidget(self.saved_images_browser)
        layout.addWidget(self.images_group)

        # Log Browser
        self.log_browser = QTextBrowser(self.centralwidget)
        self.log_browser.setGeometry(QRect(10, 580, 1180, 100))
        self.log_browser.setStyleSheet("background-color: #2e2e2e; color: green; border: none;")

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "相机与检测查看器"))
        self.start_camera_button.setText(_translate("MainWindow", "启动相机"))
        self.start_detection_button.setText(_translate("MainWindow", "启动检测"))
        self.open_folder_button.setText(_translate("MainWindow", "打开结果文件夹"))
        self.robot_comm_button.setText(_translate("MainWindow", "机器人通信"))
        self.robot_start_button.setText(_translate("MainWindow", "机器人启动"))
        self.alert_label.setText(_translate("MainWindow", "无报警"))