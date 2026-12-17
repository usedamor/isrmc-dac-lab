# Independent Work No. 2: Bell-LaPadula mandatory access control model
Information Security Risk Management and Compliance (Assignment 2, Week 2), Astana IT University.

    python3 blp.py 7         # variant 7: 9 subjects, 4 objects, random labels
    python3 blp.py 7 7       # the model used in the report
    python3 test_blp.py      # checks, including Example 2 of the guideline
    python3 shoot.py         # terminal screenshots into shots/

Commands after login: `read`, `write`, `change`, `exit`. Type `quit` at `Login:` to stop.
Rules: No Read Up (read if x(O) <= x(S)), No Write Down (write if x(O) >= x(S)), change only up to the initial clearance.

System Z demo (seed 7): User3 read 1 -> write 4 (denied) -> change NONCONFIDENTIAL -> write 4 -> exit -> User1 read 4.

Author: Ramazan Daurenbek, group CS-2412.

## AI acknowledgement
Generative AI was used to write and test the program and to draft the documentation. The author reviewed the content to verify its accuracy and reliability.
