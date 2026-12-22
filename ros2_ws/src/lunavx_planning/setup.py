from setuptools import find_packages, setup


package_name = "lunavx_planning"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/lunavx_planning.yaml"]),
        ("share/" + package_name + "/launch", ["launch/lunavx_planning.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="LunaNav-X Team",
    maintainer_email="team@example.com",
    description="Terrain-aware planning for LunaNav-X.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "lunavx_planner_node = lunavx_planning.planner_node:main",
            "lunavx_planner_test = lunavx_planning.cli:main",
        ],
    },
)
