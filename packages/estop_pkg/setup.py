from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'estop_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*.launch.py'))
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nuc10',
    maintainer_email='nuc10@todo.todo',
    description='E-STOP serial bridge package with safety stop and cmd gate node',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'estop_serial_bridge = estop_pkg.estop_serial_bridge:main',
            'estop_safety_stop = estop_pkg.estop_safety_stop:main',
            'estop_cmd_gate = estop_pkg.estop_cmd_gate:main',
        ],
    },
)
