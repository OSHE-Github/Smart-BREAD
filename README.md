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
For the prototype stage of Smart BREAD, the primary design focus revolved around low cost for a first revision. Mechanically, the design for the conveyor frames was driven by the available material from **[Electric Wheelchair](https://oshe.io/projects/electric-wheelchair/)**. Constructing the modules from 80-20 also allowed quick adjustment and a robust initial prototype. The I/O slices were also designed to be interchangeable with each other physically to reduce costs. The HMI was designed to be both easy to replicate, and also easy to navigate by maintaining consistent positions of major navigation buttons. Due to lack of space and materials we are focusing on a smaller scale than what we hope it can expand to. Some of our design decisions lend themselves to that but we are striving to keep the design robust enough to stave off structural issues when it is scaled.

### Design Decisions
#### Switching From Nano to Pico
During the designing of our PCBs we chose to switch from Arduino Nanos to Raspberry Pi Pico 2s while this might seem overkill we did it for a few reasons. Firstly, the faster clock speed was useful for the processing we were doing and made the system more compatable with microstepping for smoother stepper motion. Second, we had to make a choice because the nano ran out of pins, and while there were some potential solutions it just didn't make sense to build in a MUX for I/O switching when changing the boad solved other issues as well. This change did not come without problems, our architechture was built for 5V so the 3.3V pico caused us to have to add a level shifter and make other edits.

#### Roller Design Evolution
The rollers for each module underwent the most significant design change on the mechanical side. Initially, they were to be 3D printed to cut down on assembly time but it was found that printing them would take a significant amount of time and filament so the design for the rollers was changed. The design that was settled upon as shown throughout the documentation here, utilizes cut PVC pipe and 3D printed end caps to secure a roller to any given shaft on our conveyor belt.

#### Changing From DC to Stepper Motors
Out initial plan was to use a large DC motor for the main driver of our conveyor. In retrospect this wasn't the greatest choice as both servos and steppers offer more advantages in this application but we were working with what we had. However, these motors ended up beeing too fast for our application and slowing them down left us with too little torque to keep them direct driven and we did not necessarily have the hardware to gear them down. This led to the discovery of large stepper motors that we overlooked before. We quickly made the switch and had a better design overall as a result.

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
