import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch_ros.actions import Node, SetParameter
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    parameters=[{
      'frame_id':'camera_link',
      'subscribe_depth':True,
      'subscribe_odom_info':True,
      'approx_sync':False,
      'wait_imu_to_init':True,
      'grid_raytracing':False,
    #   'grid_min_ground_height':-0.1,
    #   'grid_normals_segmentation':True,
    #   'grid_normals_z_min':0.1,
    #   'grid_normals_z_max':10.0,
    #   'grid_max_ground_angle':10.0  # degrees
    }]

    remappings=[
          ('imu', '/imu/data'),
          ('rgb/image', '/camera/color/image_raw'),
          ('rgb/camera_info', '/camera/color/camera_info'),
          ('depth/image', '/camera/aligned_depth_to_color/image_raw')]

    return LaunchDescription([

        # Launch arguments
        DeclareLaunchArgument(
            'unite_imu_method', default_value='2',
            description='0-None, 1-copy, 2-linear_interpolation. Use unite_imu_method:="1" if imu topics stop being published.'),

        # Make sure IR emitter is enabled
        SetParameter(name='depth_module.emitter_enabled', value=1),

        # Launch camera driver
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([os.path.join(
                get_package_share_directory('realsense2_camera'), 'launch'),
                '/rs_launch.py']),
                launch_arguments={'camera_namespace': '',
                                  'enable_gyro': 'true',
                                  'enable_accel': 'true',
                                  'unite_imu_method': LaunchConfiguration('unite_imu_method'),
                                  'align_depth.enable': 'true',
                                  'enable_sync': 'true',
                                  'rgb_camera.profile': '640x360x30',
                                  'filters': 'decimation,spatial,temporal,hole_filling',

                                  'decimation_filter.enable': 'true',
                                  'decimation_filter.filter_magnitude': '2',

                                  'spatial_filter.enable': 'true',
                                  'spatial_filter.filter_smooth_alpha': '0.5',
                                  'spatial_filter.filter_smooth_delta': '20',
                                  'spatial_filter.holes_fill': '1',

                                  # Temporal
                                  'temporal_filter.enable': 'true',
                                  'temporal_filter.filter_smooth_alpha': '0.4',
                                  'temporal_filter.filter_smooth_delta': '20',

                                  # Hole Filling
                                  'hole_filling_filter.enable': 'true',
                                  'hole_filling_filter.mode': '2',
                                  
                                  
                                  }.items(),
        ),

        Node(
            package='rtabmap_odom', executable='rgbd_odometry', output='screen',
            parameters=parameters,
            remappings=remappings),

        Node(
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=parameters,
            remappings=remappings,
            arguments=['-d']),

        Node(
            package='rtabmap_viz', executable='rtabmap_viz', output='screen',
            parameters=parameters,
            remappings=remappings),

        # Compute quaternion of the IMU
        Node(
            package='imu_filter_madgwick', executable='imu_filter_madgwick_node', output='screen',
            parameters=[{'use_mag': False, 
                         'world_frame':'enu', 
                         'publish_tf':False}],
            remappings=[('imu/data_raw', '/camera/imu')]),
    ])
