# Smart BREAD

<div align="center">
 <img src="/Images/20261111_185119.jpg" alt="Smart BREAD System">
</div>

## Summary
The Smart BREAD project is designed to allow BREAD to better communicate with, and directly utilize much higher amounts of compute than the microcontroller on the loaf can provide. In addition, the software interface will be used to interact with a real world system in a way that is not possible through the loaf alone. This use case being object detection and general purpose sorting. The object detection utilized in this semester’s work was able to max out a 400mbps connection via USB 2.0, which is well past the maximum bandwidth of CAN at 1mbps. This document details each individual component of the project that contributed to our project specification at the beginning of the semester. This document contains build and usage instructions for 3 new slices, and 2 new boards attached to those slices. The slices being the Input and Output slices, which are general purpose IO akin to a PLC, which can be controlled by either a microcontroller, or a computer through the use of the correct CAN commands. The third slice is the USB-CAN slice, which is a functional prototype of a possible USB interface that could later be integrated into the loaf directly, but has not been during this semester due to budget and ordering constraints. The limitations of the size of the slices required us to make a daughter board for each of the input and output slices, since our desired IO could not fit onto one PCB with a wide enough connector directly. A stepper control board was also designed to be controlled via the general purpose IO, and serves as a demonstration of the basic capabilities of the output slice. The conveyor belt is designed to be made with readily available components, and requires no specialized equipment to assemble beyond basic tools. The motors of the belt are also driven using the GPIO of the Output slice, by generating a PWM signal to set the speed of the motors that drive it. The input slice is not utilized in the current setup, but plans to use it are underway and will be implemented going forward.

Smart BREAD is built by students of the **[Open Source Hardware Enterprise (oshe.io)](https://oshe.io)** at Michigan
Technological University.

**Project state: functional prototype (Fall 2026).** Prototype conveyor belt system function and able to interact with HMI over BREAD.

## Methodology
For the prototype stage of Smart BREAD, the primary design focus revolved around low cost for a first revision. Mechanically, the design for the conveyor frames was driven by the available material from **[Electric Wheelchair](https://oshe.io/projects/electric-wheelchair/)**. Constructing the modules from 80-20 also allowed quick adjustment and a robust initial prototype. The I/O slices were also designed to be interchangeable with each other physically to reduce costs. The HMI was designed to be both easy to replicate, and also easy to navigate by maintaining consistent positions of major navigation buttons.

## Instructions
Project bills of materials are located in ![Bills of Materials](/Documents/Bills%20of%20Materials)

Project assembly instructions are located in ![Assembly Instructions](/Documents/Assembly%20Instructions)

## Team

**Current team (Fall 2026):** Raymond N, Bradley B, Ethan K, Grant B, Ian B.


## Project Sponsors
<img src="/Images/lmr_logo.png" alt="LMR Consulting" width="320">

Thank you to **LMR Consulting** for donating parts for our use. We would not have been able to do what we did without you.

---

## License
All hardware licensing is located in detail in ![LICENSE-HARDWARE](/LICENSE-HARDWARE)
All software licensing is located in detail in ![LICENSE-SOFTWARE](/LICENSE-SOFTWARE)

---
*Developed under the Michigan Technological University Open Source Hardware Enterprise ([oshe.io](https://oshe.io)).*
