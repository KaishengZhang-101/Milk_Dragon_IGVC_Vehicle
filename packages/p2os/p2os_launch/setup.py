from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'p2os_launch'

setup(
    name=package_name,
    version='2.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install all launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # Install config files
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Hunter L. Allen',
    maintainer_email='hunter@openrobotics.org',
    description='Launch files for p2os_driver',
    license='BSD',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ]
    },
)
