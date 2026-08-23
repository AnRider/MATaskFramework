from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'mission_manager'

setup(
    name=package_name,
    version="0.1.0",

    # Packages to export
    package_dir={"": "src"},
    packages=find_packages(where="src"),    # ,exclude=['tests','logs'] TODO

    # Includes 
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        # Include package.xml file
        (os.path.join('share', package_name), ['package.xml']),
        # Include all launch files.
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    
    install_requires=['setuptools'],
    zip_safe=True,

    # Scripts
    entry_points={
        'console_scripts': [
            'mission_manager_node = mission_manager.mission_manager_node:run_mission_manager_node',
        ],
    },
)