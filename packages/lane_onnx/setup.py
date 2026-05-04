from setuptools import setup
from glob import glob
import os

package_name = 'lane_onnx'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # ✅ 安装模型到 share/lane_onnx/models/
        (os.path.join('share', package_name, 'models'), glob('models/*.onnx')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ch1',
    maintainer_email='ch1@todo.todo',
    description='ONNX lane detection node',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'dummy_lane_pub = lane_onnx.dummy_lane_pub:main',
            'lane_onnx_node = lane_onnx.lane_onnx_node:main',
        ],
    },
)
