import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'ur5_click_controller'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Marek',
    maintainer_email='marek@swierbel.pl',
    description='Interfejs sterowania robotem UR5 przez klikniecie w RViz2.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'click_to_ur5 = ur5_click_controller.click_to_ur5:main',
        ],
    },
)
