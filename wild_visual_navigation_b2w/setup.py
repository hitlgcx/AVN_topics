import os
from glob import glob
from setuptools import setup

package_name = "wild_visual_navigation_b2w"

setup(
    name=package_name,
    version="0.0.1",
    packages=[],
    data_files=[
        (os.path.join("share", "ament_index", "resource_index", "packages"), ["resource/" + package_name]),
        (os.path.join("share", package_name), ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.py")),
        (os.path.join("lib", package_name), [
            "scripts/b2w_state_converter",
            "scripts/b2w_camera_node",
            "scripts/b2w_vel_relay",
        ]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
)
