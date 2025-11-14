import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
from cv_bridge import CvBridge
import sys
import cv2
import os
import subprocess
import platform
from .submodule.UI_window import Ui_MainWindow

class UIController(Node, QMainWindow):
    def __init__(self):
        super().__init__('ui_controller')
        QMainWindow.__init__(self)
        
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        self.bridge = CvBridge()
        self.latest_camera_image = None
        self.latest_detection_image = None
        self.camera_process = None
        self.detection_process = None
        self.robot_comm_process = None  # 新增：机器人通信进程
        self.robot_start_process = None  # 新增：机器人启动进程

        self.ui.image_label.setText("无保存的检测图像")
        
        self.image_timer = QTimer(self)
        self.image_timer.timeout.connect(self.update_image)
        self.image_timer.start(30)
        
        self.spin_timer = QTimer(self)
        self.spin_timer.timeout.connect(self.spin_ros)
        self.spin_timer.start(100)
        
        # 连接按钮信号
        self.ui.start_camera_button.toggled.connect(self.toggle_camera)
        self.ui.start_detection_button.toggled.connect(self.toggle_detection)
        self.ui.open_folder_button.clicked.connect(self.open_output_folder)
        self.ui.robot_comm_button.toggled.connect(self.toggle_robot_comm)  # 新增
        self.ui.robot_start_button.toggled.connect(self.toggle_robot_start)  # 新增
        
        self.camera_sub = self.create_subscription(
            Image,
            '/my_camera/pylon_ros2_camera_node/image_raw',
            self.camera_callback,
            10)
        
        self.detection_sub = self.create_subscription(
            Image,
            '/pzj_image',
            self.detection_callback,
            10)
        
        self.alert_sub = self.create_subscription(
            String,
            '/alerts',
            self.alert_callback,
            10)
        
        self.results_sub = self.create_subscription(
            String,
            '/detection_results',
            self.detection_results_callback,
            10)
        
        self.saved_images_sub = self.create_subscription(
            String,
            '/saved_images',
            self.saved_images_callback,
            10)
        
        self.detection_cwd = os.path.expanduser("~/ros2_openvino_ws")
        self.detection_commands = {
            "PCB缺陷": f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && source /opt/intel/openvino_2024/setupvars.sh && source install/local_setup.bash && ros2 run yolo_target_detection shiyan --type pcb",
            "电子元件": f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && source /opt/intel/openvino_2024/setupvars.sh && source install/local_setup.bash && ros2 run yolo_target_detection electronic_detection --type component",
            "焊接": f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && source /opt/intel/openvino_2024/setupvars.sh && source install/local_setup.bash && ros2 run yolo_target_detection weld_detection --type welding",
        }
        


    # 新增：机器人通信切换函数
    def toggle_robot_comm(self, checked):
        try:
            if checked:
                self.ui.robot_comm_button.setText("停止通信")
                self.ui.robot_comm_led.setStyleSheet("background-color: green; border-radius: 15px;")
                robot_comm_command = f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && cd ~/fishbot_ws && source install/local_setup.bash && ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200 -v6"
                self.robot_comm_process = subprocess.Popen(robot_comm_command, shell=True, executable='/bin/bash', cwd=self.detection_cwd)
                self.log("通信启动")
            else:
                self.ui.robot_comm_button.setText("启动通信")
                self.ui.robot_comm_led.setStyleSheet("background-color: red; border-radius: 15px;")
                if self.robot_comm_process:
                    self.robot_comm_process.terminate()
                    self.robot_comm_process = None
                self.log("通信停止")
        except Exception as e:
            self.log(f"通信错误: {str(e)}")

    # 新增：机器人启动切换函数
    def toggle_robot_start(self, checked):
        try:
            if checked:
                self.ui.robot_start_button.setText("停止机器人")
                self.ui.robot_start_led.setStyleSheet("background-color: green; border-radius: 15px;")
                robot_start_command = f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && cd ~/robot_arm && source install/local_setup.bash && ros2 run arm_control arm_control_node"
                self.robot_start_process = subprocess.Popen(robot_start_command, shell=True, executable='/bin/bash', cwd=self.detection_cwd)
                self.log("机器人启动")
            else:
                self.ui.robot_start_button.setText("启动机器人")
                self.ui.robot_start_led.setStyleSheet("background-color: red; border-radius: 15px;")
                if self.robot_start_process:
                    self.robot_start_process.terminate()
                    self.robot_start_process = None
                self.log("机器人停止")
        except Exception as e:
            self.log(f"机器人出现错误: {str(e)}")

    def toggle_camera(self, checked):
        try:
            if checked:
                self.ui.start_camera_button.setText("停止相机")
                self.ui.camera_led.setStyleSheet("background-color: green; border-radius: 15px;")
                camera_command = f"export ROS_DOMAIN_ID={os.environ.get('ROS_DOMAIN_ID', '0')} && cd ~/basler_ws && source install/local_setup.bash && ros2 launch pylon_ros2_camera_wrapper pylon_ros2_camera.launch.py width:=640 height:=480"
                self.camera_process = subprocess.Popen(camera_command, shell=True, executable='/bin/bash', cwd=self.detection_cwd)
                self.log("相机启动")
            else:
                self.ui.start_camera_button.setText("启动相机")
                self.ui.camera_led.setStyleSheet("background-color: red; border-radius: 15px;")
                if self.camera_process:
                    self.camera_process.terminate()
                    self.camera_process = None
                self.log("相机停止")
        except Exception as e:
            self.log(f"相机切换错误: {str(e)}")

    def toggle_detection(self, checked):
        try:
            if checked:
                detection_type = self.ui.detection_type_combo.currentText()
                if self.detection_process:
                    self.detection_process.terminate()
                    self.detection_process = None
                command = self.detection_commands.get(detection_type)
                if not command:
                    self.log(f"错误: 未定义 {detection_type} 的命令")
                    self.ui.start_detection_button.setChecked(False)
                    return
                self.ui.start_detection_button.setText("停止检测")
                self.ui.detection_led.setStyleSheet("background-color: green; border-radius: 15px;")
                self.detection_process = subprocess.Popen(command, shell=True, executable='/bin/bash', cwd=self.detection_cwd)
                self.log(f"正在启动 {detection_type} 检测")
            else:
                self.ui.start_detection_button.setText("启动检测")
                self.ui.detection_led.setStyleSheet("background-color: red; border-radius: 15px;")
                if self.detection_process:
                    self.detection_process.terminate()
                    self.detection_process = None
                self.log("检测停止")
        except Exception as e:
            self.log(f"检测切换错误: {str(e)}")

    def open_output_folder(self):
        try:
            output_folder = os.path.expanduser("~/ros2_output_images")
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            if platform.system() == "Windows":
                os.startfile(output_folder)
            elif platform.system() == "Darwin":
                subprocess.run(["open", output_folder])
            else:
                subprocess.run(["xdg-open", output_folder])
            self.log(f"打开结果文件夹: {output_folder}")
        except Exception as e:
            self.log(f"打开结果文件夹错误: {str(e)}")

    def camera_callback(self, msg):
        self.get_logger().info("收到相机图像")
        self.latest_camera_image = msg

    def detection_callback(self, msg):
        self.get_logger().info("收到检测图像")
        self.latest_detection_image = msg

    def alert_callback(self, msg):
        self.get_logger().info(f"收到报警消息: {msg.data}")
        self.ui.alert_browser.append(f'<span style="color: red;">{msg.data}</span>')
        self.ui.alert_browser.verticalScrollBar().setValue(
            self.ui.alert_browser.verticalScrollBar().maximum())

    def detection_results_callback(self, msg):
        self.get_logger().info(f"收到检测结果: {msg.data}")
        self.ui.detection_results_browser.append(msg.data)
        self.ui.detection_results_browser.verticalScrollBar().setValue(
            self.ui.detection_results_browser.verticalScrollBar().maximum())

    def saved_images_callback(self, msg):
        self.get_logger().info(f"收到保存图像通知: {msg.data}")
        self.ui.saved_images_browser.append(msg.data)
        self.ui.saved_images_browser.verticalScrollBar().setValue(
            self.ui.saved_images_browser.verticalScrollBar().maximum())
        
        # 提取图像路径并显示
        image_path = msg.data.split(": ")[-1]
        if os.path.exists(image_path):
            cv_image = cv2.imread(image_path)
            if cv_image is not None:
                height, width, channel = cv_image.shape
                bytes_per_line = channel * width
                q_image = QImage(cv_image.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
                pixmap = QPixmap.fromImage(q_image)
                scaled_pixmap = pixmap.scaled(self.ui.image_label.size(), Qt.KeepAspectRatio)
                self.ui.image_label.setPixmap(scaled_pixmap)
                self.get_logger().info("已更新保存的检测图像")
            else:
                self.get_logger().error(f"无法读取图像: {image_path}")
                self.ui.image_label.setText("无法读取图像")
        else:
            self.get_logger().error(f"图像路径不存在: {image_path}")
            self.ui.image_label.setText("图像路径不存在")

    def update_image(self):
        try:
            # 更新相机图像
            if self.latest_camera_image:
                cv_image = self.bridge.imgmsg_to_cv2(self.latest_camera_image, desired_encoding='bgr8')
                height, width, channel = cv_image.shape
                bytes_per_line = channel * width
                q_image = QImage(cv_image.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
                pixmap = QPixmap.fromImage(q_image)
                scaled_pixmap = pixmap.scaled(self.ui.camera_label.size(), Qt.KeepAspectRatio)
                self.ui.camera_label.setPixmap(scaled_pixmap)
                self.get_logger().info("已更新相机图像")
        except Exception as e:
            self.get_logger().error(f"图像更新错误：{str(e)}")
            self.log(f"图像更新错误：{str(e)}")

    def spin_ros(self):
        rclpy.spin_once(self, timeout_sec=0.1)

    def log(self, message):
        self.ui.log_browser.append(message)
        self.ui.log_browser.verticalScrollBar().setValue(
            self.ui.log_browser.verticalScrollBar().maximum())
        if "error" in message.lower():
            self.ui.alert_browser.append(f'<span style="color: red;">{message}</span>')
            self.ui.alert_browser.verticalScrollBar().setValue(
                self.ui.alert_browser.verticalScrollBar().maximum())

    def closeEvent(self, event):
        if self.camera_process:
            self.camera_process.terminate()
        if self.detection_process:
            self.detection_process.terminate()
        if self.robot_comm_process:  # 新增：关闭机器人通信进程
            self.robot_comm_process.terminate()
        if self.robot_start_process:  # 新增：关闭机器人启动进程
            self.robot_start_process.terminate()
        event.accept()

def main(args=None):
    rclpy.init(args=args)
    app = QApplication(sys.argv)
    controller = UIController()
    controller.show()
    app.exec_()
    rclpy.shutdown()

if __name__ == '__main__':
    main()