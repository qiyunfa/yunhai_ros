# Test it with REEM

* be published with respect to the robot base_link frame:

```shell
ros2  launch aruco_ros single.launch.py  marker_id:=26  marker_size:=0.027   eye:="right"  ref_frame:=/base_link
```

* Visualize the result

```shell
ros2 run image_view image_view image:=/aruco_single/result
```

<img align="right" src=data/axis.png/>
