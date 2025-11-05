# Sameer Saad - IMU Serial ROS2 Publisher Node

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import serial
import math

class ImuSerialPublisher(Node):
    def __init__(self):
        super().__init__('imu')
        self.publisher_ = self.create_publisher(Imu, '/imu', 10)
        
        # Serial setup (adjust port)
        self.ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
        self.get_logger().info('IMU Serial Node started. Listening on /dev/ttyUSB0')
        
        # Publish at ~10 Hz
        self.timer = self.create_timer(0.1, self.timer_callback)

    def timer_callback(self):
        line = self.ser.readline().decode('utf-8').strip()
        if not line:
            return
        try:
            roll, pitch, yaw, ax, ay, az, gx, gy, gz = map(float, line.split(','))
        except ValueError:
            return  # Skip incomplete line
        
        msg = Imu()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "imu_link"
        
        # Convert roll, pitch, yaw → quaternion
        q = self.euler_to_quaternion(roll, pitch, yaw)
        msg.orientation.x = q[0]
        msg.orientation.y = q[1]
        msg.orientation.z = q[2]
        msg.orientation.w = q[3]
        
        # Linear acceleration
        msg.linear_acceleration.x = ax
        msg.linear_acceleration.y = ay
        msg.linear_acceleration.z = az
        
        # Angular velocity
        msg.angular_velocity.x = gx
        msg.angular_velocity.y = gy
        msg.angular_velocity.z = gz

        self.publisher_.publish(msg)

    def euler_to_quaternion(self, roll, pitch, yaw):
        # Convert degrees → radians
        roll = math.radians(roll)
        pitch = math.radians(pitch)
        yaw = math.radians(yaw)
        qx = math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) - math.cos(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
        qy = math.cos(roll/2) * math.sin(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.cos(pitch/2) * math.sin(yaw/2)
        qz = math.cos(roll/2) * math.cos(pitch/2) * math.sin(yaw/2) - math.sin(roll/2) * math.sin(pitch/2) * math.cos(yaw/2)
        qw = math.cos(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
        return (qx, qy, qz, qw)


def main(args=None):
    rclpy.init(args=args)
    node = ImuSerialPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
