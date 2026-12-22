from setuptools import find_packages, setup


package_name = "lunavx_ai"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/lunavx_vision.yaml"]),
        ("share/" + package_name + "/config", ["config/lunavx_dataset.yaml"]),
        ("share/" + package_name + "/launch", ["launch/lunavx_vision.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="LunaNav-X Team",
    maintainer_email="team@example.com",
    description="Custom lunar terrain perception for LunaNav-X.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "lunavx_vision_node = lunavx_ai.vision_node:main",
            "lunavx_train = lunavx_ai.train:main",
            "lunavx_export = lunavx_ai.export:main",
        ],
    },
)
