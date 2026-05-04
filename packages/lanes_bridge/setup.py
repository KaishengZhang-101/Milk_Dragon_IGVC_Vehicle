from setuptools import setup
package_name = 'lanes_bridge'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', [f'resource/{package_name}']),
        ('share/'+package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='Lane inference node (ROS2 Humble)',
    entry_points={
        'console_scripts': [
            'node_infer = lanes_bridge.node_infer:main',
        ],
    },
)
