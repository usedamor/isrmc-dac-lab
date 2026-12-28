# ISRMC labs
Information Security Risk Management and Compliance, Astana IT University. Variant 7.

- Independent Work No. 1, discretionary access control model: this folder (below).
- Independent Work No. 2 (Assignment 2), Bell-LaPadula mandatory access control model: [bell_lapadula/](bell_lapadula/).
- Assignment 4 and Independent Work No. 4, emerging threats and investment efficiency: [emerging_threats_investment/](emerging_threats_investment/).

## Independent Work No. 1: discretionary access control model

    python3 dac.py 7         # variant 7: 9 subjects, 4 objects, random matrix
    python3 dac.py 7 7       # the matrix used in the report (seed 7)
    python3 demo.py          # shows the chosen seed and demo plan
    python3 shoot.py         # terminal screenshots into shots/
    python3 test_dac.py      # checks

Commands after login: `read`, `write`, `grant`, `quit`. Type `exit` at `User:` to stop.
A user can grant a right only if they hold Delegate Rights and that right on the object.

Author: Ramazan Daurenbek ([@usedamor](https://github.com/usedamor)), group CS-2412.

## AI acknowledgement
Generative AI was used to write and test the program and to draft the documentation. The author reviewed the content to verify its accuracy and reliability.
