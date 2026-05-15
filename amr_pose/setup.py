import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'amr_pose'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='Helper package for AMR pose and TF broadcasting',
    license='TODO: License declaration',
    tests_require=['pytest', 'launch_testing', 'launch_testing_ros'],
    entry_points={
        'console_scripts': [
            'initial_pose_publisher = amr_pose.initial_pose_publisher:main',
            'odom2baselink = amr_pose.odom2baselink:main',
        ],
    },
)
