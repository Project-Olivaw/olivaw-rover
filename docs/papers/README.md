# Related papers and projects

A reading list for taking this robot further. Every link was opened when the entry was added
(10 and 11 December 2026). Links marked "(publisher page)" load in a browser but refuse automated
clients. **Read first** marks the four to start with.

## How do you measure and correct odometry?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Borenstein, Feng. *Measurement and correction of systematic odometry errors in mobile robots.* IEEE Transactions on Robotics and Automation 12(6), 1996. [doi](https://doi.org/10.1109/70.544770) (publisher page) | The UMBmark square test. Derivation 03 re-derives it for a robot driven by hand |
| | Kelly. *Linearized Error Propagation in Odometry.* IJRR 23(2), 2004. [pdf](https://www.ri.cmu.edu/pub_files/pub4/kelly_alonzo_2004_1/kelly_alonzo_2004_1.pdf) | How each error source grows along a path: why a closed square hides some errors and shows others |
| | Antonelli, Chiaverini, Fusco. *A calibration method for odometry of mobile robots based on the least-squares technique.* IEEE Transactions on Robotics 21(5), 2005. [link](https://ieeexplore.ieee.org/document/1512356) (publisher page) | Calibration from arbitrary paths, the step after three fixed experiments |
| | Censi, Franchi, Marchionni, Oriolo. *Simultaneous Calibration of Odometry and Sensor Parameters for Mobile Robots.* IEEE Transactions on Robotics 29(2), 2013. [link](https://authors.library.caltech.edu/records/b4rqz-r2t27) | Calibrating the odometry and the lidar's mounting together, with no tape measure |

## Why does a skid-steer robot not turn the way its wheels say?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Mandow, Martinez, Morales, Blanco, Garcia-Cerezo, Gonzalez. *Experimental kinematics for wheeled skid-steer mobile robots.* IROS 2007. [link](https://ieeexplore.ieee.org/document/4399139) (publisher page) | The effective track as a measured quantity, on a four-wheel robot like this one |
| | Martinez, Mandow, Morales, Pedraza, Garcia-Cerezo. *Approximating Kinematics for Tracked Mobile Robots.* IJRR 24(10), 2005. [link](https://journals.sagepub.com/doi/10.1177/0278364905058239) (publisher page, paywalled) | Instantaneous centres of rotation: the model behind the track factor |
| | Anousaki, Kyriakopoulos. *A dead-reckoning scheme for skid-steered vehicles in outdoor environments.* ICRA 2004. [link](https://ieeexplore.ieee.org/document/1307211) (publisher page) | An experimental odometry model and its fusion |
| | Pentzer, Brennan, Reichard. *Model-based Prediction of Skid-steer Robot Kinematics Using Online Estimation of Track Instantaneous Centers of Rotation.* Journal of Field Robotics 31(3), 2014. [link](https://onlinelibrary.wiley.com/doi/10.1002/rob.21509) (publisher page) | Estimating the track factor while driving: the next step if one constant per floor is not enough |
| | Wang, Wu, Liang, Han, Chen, Zhao. *Analysis and Experimental Kinematics of a Skid-Steering Wheeled Robot Based on a Laser Scanner Sensor.* Sensors 15(5), 2015. [link](https://www.mdpi.com/1424-8220/15/5/9681) | Using the lidar as ground truth for the same model, open access |

## How do you fuse encoders and a gyro, and know the filter is honest?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Labbe. *Kalman and Bayesian Filters in Python.* [book](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python) | The EKF from first principles, with code. Read before derivation 02 |
| | Moore, Stouch. *A Generalized Extended Kalman Filter Implementation for the Robot Operating System.* IAS-13, 2014. [pdf](https://raw.githubusercontent.com/cra-ros-pkg/robot_localization/ros2/doc/robot_localization_ias13_revised.pdf) | What the standard package does; ours is its smallest special case |
| | Bar-Shalom, Li, Kirubarajan. *Estimation with Applications to Tracking and Navigation.* Wiley, 2001. [publisher](https://www.wiley.com/en-us/Estimation+with+Applications+to+Tracking+and+Navigation%3A+Theory+Algorithms+and+Software-p-9780471416555) | Filter consistency and the NEES test used in the square test |
| | Sola. *Quaternion kinematics for the error-state Kalman filter.* 2017. [arXiv](https://arxiv.org/abs/1711.02508) | For the day the robot leaves the plane |
| | Thrun, Burgard, Fox. *Probabilistic Robotics.* MIT Press, 2005. [companion site](https://robots.stanford.edu/probabilistic-robotics/) | Odometry motion models, chapter by chapter the rest of the roadmap |

## How does odometry help the map?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Olson. *Real-Time Correlative Scan Matching.* ICRA 2009. [pdf](https://april.eecs.umich.edu/pdfs/olson2009icra.pdf) | Scan matching as a search around a guess: the odometry is that guess |
| | Hess, Kohler, Rapp, Andor. *Real-Time Loop Closure in 2D LIDAR SLAM.* ICRA 2016. [link](https://research.google/pubs/real-time-loop-closure-in-2d-lidar-slam/) | Cartographer: submaps, and where odometry enters |
| | Grisetti, Kummerle, Stachniss, Burgard. *A Tutorial on Graph-Based SLAM.* IEEE ITS Magazine 2(4), 2010. [pdf](http://ais.informatik.uni-freiburg.de/staff/stachnis/pdf/grisetti10titsmag.pdf) | Odometry as edges of a pose graph |
| | Zhang, Singh. *LOAM: Lidar Odometry and Mapping in Real-time.* RSS 2014. [pdf](https://www.roboticsproceedings.org/rss10/p07.pdf) | Motion distortion of a sweeping lidar and its correction: the idea behind derivation 05 |
| | Macenski, Jambrecic. *SLAM Toolbox: SLAM for the dynamic world.* JOSS, 2021. [link](https://joss.theoj.org/papers/10.21105/joss.02783) | What a maintained 2D SLAM expects from odometry |

## What comes after the map?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| | Fox, Burgard, Dellaert, Thrun. *Monte Carlo Localization: Efficient Position Estimation for Mobile Robots.* AAAI 1999. [pdf](https://cdn.aaai.org/AAAI/1999/AAAI99-050.pdf) | Localisation in a known map with a particle filter |
| | Fox. *KLD-Sampling: Adaptive Particle Filters.* NIPS 2001. [link](https://papers.nips.cc/paper/2001/hash/c5b2cebf15b205503560c4e8e6d1ea78-Abstract.html) | How many particles: what AMCL adds |
| | Fox, Burgard, Thrun. *The Dynamic Window Approach to Collision Avoidance.* 1997. [pdf](https://www.ri.cmu.edu/pub_files/pub1/fox_dieter_1997_1/fox_dieter_1997_1.pdf) | A local planner that respects speed and acceleration limits |
| | Coulter. *Implementation of the Pure Pursuit Path Tracking Algorithm.* CMU-RI-TR-92-01, 1992. [pdf](https://www.ri.cmu.edu/pub_files/pub3/coulter_r_craig_1992_1/coulter_r_craig_1992_1.pdf) | The simplest path follower that works |
| | Yamauchi. *A Frontier-Based Approach for Autonomous Exploration.* CIRA 1997. [pdf, course mirror](https://faculty.iiit.ac.in/~mkrishna/YamauchiFrontier.pdf) | Exploration as "drive to the nearest edge of the known" |

## Open-source projects

| Project | What to read in it |
| --- | --- |
| [robot_localization](https://github.com/cra-ros-pkg/robot_localization) | The reference EKF for wheel odometry and IMU; compare its configuration with our six states |
| [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) | How a scan matcher consumes an odometry guess |
| [nav2_amcl](https://github.com/ros-navigation/navigation2/tree/main/nav2_amcl) | The odometry motion model's noise parameters: what the square test measures |
| [laser_geometry](https://github.com/ros-perception/laser_geometry) | Scan projection with per-point time, the usual place deskew happens |
| [linorobot2](https://github.com/linorobot/linorobot2) | A complete small robot with the same sensors, including a four-wheel skid-steer base |
| [cartographer](https://github.com/cartographer-project/cartographer) | Reference 2D SLAM |
| [evo](https://github.com/MichaelGrupp/evo) | Trajectory error metrics, for when there is ground truth |
| [rplidar_sdk](https://github.com/Slamtec/rplidar_sdk) | The lidar's protocol, including the start flag derivation 05 relies on |
| [ros_astra_camera](https://github.com/orbbec/ros_astra_camera), [OpenNI2](https://github.com/structureio/OpenNI2), [OrbbecSDK_v2](https://github.com/orbbec/OrbbecSDK_v2) | The Astra Pro's depth protocol: the reading for the future Rust driver |
| [libuvc](https://github.com/libuvc/libuvc) | USB video class, the Astra Pro's colour stream |
| [esp-hal](https://github.com/esp-rs/esp-hal), [trouble](https://github.com/embassy-rs/trouble), [embassy](https://embassy.dev) | The firmware's foundations |
| [ESP32 pulse counter](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/pcnt.html) | The peripheral that counts the encoders |
| [CadQuery](https://cadquery.readthedocs.io) | The CAD kernel of `hardware/cad/build.py` |
