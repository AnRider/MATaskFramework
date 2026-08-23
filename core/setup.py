from setuptools import setup, find_packages
import os

package_name = 'core'

setup(
    name=package_name,
    version="0.1.0",

    # Packages to export
    package_dir={"": "src"},
    packages=find_packages(where="src"),

    # Includes 
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        # Include package.xml file
        (os.path.join('share', package_name), ['package.xml'])
    ],
    
    install_requires=['setuptools'],
    zip_safe=True,

)