from setuptools import find_packages, setup


package_name = "lunavx_mission"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/lunavx_mission.yaml"]),
        ("share/" + package_name + "/launch", ["launch/lunavx_mission.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="LunaNav-X Team",
    maintainer_email="team@example.com",
    description="LUPEX-style rover mission state machine.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "lunavx_mission_node = lunavx_mission.mission_node:main",
        ],
    },
)
