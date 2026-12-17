# Vidya Open: lesson standard for mathematics (objectives, common mistakes, summary, textbook facts)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
# Content licence: CC BY-SA 4.0.
"""The lesson standard (decision D21) asks every lesson for:
  objectives  2-3 things the learner will be able to do ("You will be able to ...")
  mistakes    the most common mistakes, each with the correct idea  [[mistake, correction], ...]
  summary     one sentence to remember
  facts       short, standard textbook statements (the only text the tutor may quote as fact). In maths they are written
              the way textbooks and dictionaries state definitions and rules, so that independent publishers can confirm
              them. Exact formulas stay in the lesson text and are checked by code (exercise answers are computed twice).
Drafted by an AI assistant (Claude, by Anthropic) under the project lead's direction; to be reviewed by maths teachers."""

M = {
    "first_numbers": {
        "objectives": ["Say the number names in order with a grown-up.", "Touch one thing for each number said."],
        "mistakes": [["Saying numbers faster than pointing, so some things are counted twice.", "Touch one thing for each number word."]],
        "summary": "Counting is saying one number word for each thing.",
        "facts": ["Counting is finding the number of objects in a group.", "In counting, each object is matched with exactly one number word."]},
    "count_10": {
        "objectives": ["Count up to 10 objects.", "Know that the last number said tells how many."],
        "mistakes": [["Starting again from one in the middle of a count.", "Keep going in order: one, two, three…"],
                     ["Counting the same object twice.", "Move or touch each object as you count it."]],
        "summary": "The last number you say tells you how many there are.",
        "facts": ["Counting is finding the number of objects in a group.", "The last number counted gives the number of objects in the group.",
                  "The counting numbers to ten are 1, 2, 3, 4, 5, 6, 7, 8, 9 and 10."]},
    "count_20": {
        "objectives": ["Count from 11 to 20.", "See that 11 to 19 are ten and some more."],
        "mistakes": [["Writing thirteen as 31.", "Thirteen is one ten and three ones, so it is written 13."]],
        "summary": "The teen numbers are ten and some more.",
        "facts": ["The numbers from 11 to 20 come after 10 when counting.", "Thirteen is the number 13."]},
    "compare": {
        "objectives": ["Compare two groups by counting.", "Use the words more, fewer and equal."],
        "mistakes": [["Thinking the group that looks bigger has more.", "Count both groups; the bigger number has more."]],
        "summary": "Count both groups: the bigger number has more.",
        "facts": ["A larger number is greater than a smaller number.", "Two groups with the same number of objects are equal in number."]},
    "shapes": {
        "objectives": ["Name a circle, triangle, square and rectangle.", "Count the sides and corners of a shape."],
        "mistakes": [["Calling every four-sided shape a square.", "A square has four equal sides; a rectangle's sides need not all be equal."]],
        "summary": "Count the sides and corners to name a shape.",
        "facts": ["A circle is a round shape with no corners.", "A triangle is a shape with three sides.", "A square has four equal sides and four right angles.",
                  "A rectangle has four sides and four right angles."]},
    "add_10": {
        "objectives": ["Add two small numbers by counting on.", "Read and write + and =."],
        "mistakes": [["Counting the starting number again when counting on.", "Start from the first number and count on the second: for 2 + 3, say 3, 4, 5."]],
        "summary": "Adding puts groups together to find the total.",
        "facts": ["Addition is putting numbers together to find a total.", "The plus sign (+) means addition.", "The equals sign (=) shows that two amounts are the same."]},
    "sub_10": {
        "objectives": ["Take away a small number by counting back.", "Read and write the minus sign."],
        "mistakes": [["Taking the bigger number from the smaller.", "In 7 − 2, start with 7 and take 2 away."]],
        "summary": "Subtracting takes some away; count what is left.",
        "facts": ["Subtraction is taking one number away from another.", "The minus sign (−) means subtraction."]},
    "place_value": {
        "objectives": ["Split a two-digit number into tens and ones.", "Explain what each digit is worth."],
        "mistakes": [["Reading 47 as four and seven.", "The 4 is 4 tens (40) and the 7 is 7 ones: 47 = 40 + 7."]],
        "summary": "The place of a digit gives its value.",
        "facts": ["Place value is the value of a digit based on its position in a number.", "In a two-digit number, the left digit is the tens digit."]},
    "add_100": {
        "objectives": ["Add two-digit numbers in columns.", "Carry a ten when the ones make 10 or more."],
        "mistakes": [["Forgetting to add the carried ten.", "Write the carried 1 above the tens column and add it in."]],
        "summary": "Add the ones first, then the tens, carrying when needed.",
        "facts": ["In column addition, the ones are added first.", "Carrying moves a ten from the ones column to the tens column."]},
    "sub_100": {
        "objectives": ["Subtract two-digit numbers in columns.", "Exchange a ten for ten ones when needed."],
        "mistakes": [["Taking the smaller digit from the bigger in every column.", "If the top ones digit is smaller, exchange one ten for ten ones first."]],
        "summary": "Start with the ones and exchange a ten when you need more ones.",
        "facts": ["In column subtraction, the ones are subtracted first.", "Borrowing exchanges one ten for ten ones."]},
    "add_sub_1000": {
        "objectives": ["Add and subtract three-digit numbers in columns.", "Line up hundreds, tens and ones."],
        "mistakes": [["Writing the numbers so the digits do not line up.", "Line up ones under ones, tens under tens, hundreds under hundreds."]],
        "summary": "Line up the columns and work from right to left.",
        "facts": ["In column methods, digits with the same place value are written in the same column.", "Column addition and subtraction start with the ones column on the right."]},
    "times_tables": {
        "objectives": ["Recall multiplication facts up to 10 × 10.", "Explain multiplication as repeated addition."],
        "mistakes": [["Adding instead of multiplying: 3 × 4 = 7.", "3 × 4 means 4 + 4 + 4 = 12."]],
        "summary": "Multiplication is repeated addition, and the order does not matter.",
        "facts": ["Multiplication is repeated addition.", "Multiplication is commutative: changing the order of the numbers does not change the product."]},
    "division_facts": {
        "objectives": ["Divide by sharing equally.", "Use times tables to divide."],
        "mistakes": [["Thinking 12 ÷ 3 and 3 ÷ 12 are the same.", "Division is not commutative: 12 ÷ 3 = 4 but 3 ÷ 12 = 1/4."]],
        "summary": "Division shares equally and undoes multiplication.",
        "facts": ["Division is splitting a number into equal parts.", "Division is the inverse of multiplication."]},
    "long_mult": {
        "objectives": ["Multiply a two-digit number by a one-digit number.", "Split a number into tens and ones to multiply."],
        "mistakes": [["Multiplying only the ones digit.", "Multiply the tens too: 23 × 4 = 20 × 4 + 3 × 4 = 92."]],
        "summary": "Split into tens and ones, multiply each, then add.",
        "facts": ["Multiplication distributes over addition.", "The result of multiplying numbers is called the product."]},
    "long_div": {
        "objectives": ["Divide a larger number by a one-digit number.", "Check a division by multiplying back."],
        "mistakes": [["Forgetting a zero in the answer when a step does not divide.", "Write 0 in the answer for that place and carry on."]],
        "summary": "Divide from the left, then check by multiplying back.",
        "facts": ["Long division works from the leftmost digit of the dividend.", "The number left over after division is called the remainder."]},
    "fractions_intro": {
        "objectives": ["Say what a fraction is.", "Name the numerator and denominator."],
        "mistakes": [["Thinking 1/4 is bigger than 1/3 because 4 is bigger than 3.", "More equal parts means each part is smaller, so 1/4 is smaller than 1/3."]],
        "summary": "A fraction is equal parts of a whole: top is parts taken, bottom is parts in all.",
        "facts": ["A fraction represents a part of a whole.", "The denominator is the bottom number of a fraction.", "The numerator is the top number of a fraction."]},
    "equiv_fractions": {
        "objectives": ["Make equivalent fractions.", "Simplify a fraction."],
        "mistakes": [["Adding the same number to top and bottom: 1/2 → 2/3.", "Multiply or divide top and bottom by the same number instead."]],
        "summary": "Multiplying or dividing top and bottom by the same number keeps the value.",
        "facts": ["Equivalent fractions are fractions that have the same value.", "A fraction is in simplest form when its numerator and denominator have no common factor other than 1."]},
    "add_frac_same": {
        "objectives": ["Add fractions with the same denominator."],
        "mistakes": [["Adding the denominators too: 1/5 + 2/5 = 3/10.", "Keep the denominator: 1/5 + 2/5 = 3/5."]],
        "summary": "Same denominator: add the numerators, keep the denominator.",
        "facts": ["To add fractions with the same denominator, add the numerators and keep the denominator."]},
    "decimals_intro": {
        "objectives": ["Read tenths and hundredths.", "Change simple decimals to fractions."],
        "mistakes": [["Thinking 0.5 is smaller than 0.25 because 5 is less than 25.", "0.5 = 0.50, which is more than 0.25."]],
        "summary": "Digits after the point are tenths, then hundredths.",
        "facts": ["The first digit after the decimal point is the tenths digit.", "The second digit after the decimal point is the hundredths digit.", "0.25 is equal to one quarter."]},
    "time": {
        "objectives": ["Read the hour and minute hands.", "Tell the time to five minutes."],
        "mistakes": [["Reading the hands the wrong way round.", "The short hand shows the hour; the long hand shows the minutes."]],
        "summary": "Short hand: hours. Long hand: minutes.",
        "facts": ["The hour hand is the shorter hand on a clock.", "The minute hand is the longer hand on a clock.", "There are 60 minutes in an hour."]},
    "perimeter_area": {
        "objectives": ["Find the perimeter of a rectangle.", "Find the area of a rectangle."],
        "mistakes": [["Mixing up perimeter and area.", "Perimeter is the distance around; area is the space inside, in square units."]],
        "summary": "Perimeter goes around; area fills the inside.",
        "facts": ["Perimeter is the distance around the edge of a shape.", "The area of a rectangle is its length multiplied by its width."]},
    "units": {
        "objectives": ["Convert between metric units of length, mass and volume."],
        "mistakes": [["Multiplying when changing to a bigger unit.", "To change centimetres to metres, divide by 100."]],
        "summary": "Kilo means thousand, centi means hundredth, milli means thousandth.",
        "facts": ["One metre is equal to 100 centimetres.", "One kilometre is equal to 1000 metres.", "One kilogram is equal to 1000 grams.", "One litre is equal to 1000 millilitres."]},
    "bar_charts": {
        "objectives": ["Read values from a bar chart.", "Compare amounts using bar heights."],
        "mistakes": [["Reading the bar's label instead of the scale.", "Go across from the top of the bar to the scale to read the value."]],
        "summary": "The height of a bar shows the amount.",
        "facts": ["A bar chart uses bars of different heights to show amounts."]},
    "negatives": {
        "objectives": ["Add and subtract negative numbers.", "Multiply negative numbers."],
        "mistakes": [["Thinking −3 is bigger than −1.", "On the number line −3 is further left, so it is smaller."],
                     ["Writing 5 − (−2) = 3.", "Subtracting a negative is adding: 5 − (−2) = 7."]],
        "summary": "Subtracting a negative adds; two negatives multiplied make a positive.",
        "facts": ["A negative number is a number less than zero.", "Subtracting a negative number is the same as adding a positive number.",
                  "The product of two negative numbers is positive."]},
    "order_ops": {
        "objectives": ["Use the order of operations.", "Work out expressions with brackets."],
        "mistakes": [["Working left to right: 2 + 3 × 4 = 20.", "Multiply first: 2 + 3 × 4 = 2 + 12 = 14."]],
        "summary": "Brackets first, then powers, then × and ÷, then + and −.",
        "facts": ["The order of operations is a rule for which calculations to do first.", "Multiplication and division are done before addition and subtraction."]},
    "primes": {
        "objectives": ["Find the factors of a number.", "Decide if a number is prime."],
        "mistakes": [["Calling 1 a prime number.", "A prime has exactly two factors; 1 has only one."], ["Thinking all odd numbers are prime.", "9 is odd but 9 = 3 × 3."]],
        "summary": "A prime number has exactly two factors: 1 and itself.",
        "facts": ["A prime number is a whole number greater than 1 whose only factors are 1 and itself.", "The number 1 is not a prime number.", "2 is the only even prime number."]},
    "hcf_lcm": {
        "objectives": ["Find the highest common factor of two numbers.", "Find the lowest common multiple of two numbers."],
        "mistakes": [["Mixing up HCF and LCM.", "HCF divides both numbers (it is small); LCM is divided by both (it is large)."]],
        "summary": "HCF: biggest number that divides both. LCM: smallest number both divide into.",
        "facts": ["The greatest common divisor of two numbers is the largest number that divides both of them.",
                  "The least common multiple of two numbers is the smallest number that is a multiple of both.",
                  "For two positive whole numbers, the product of the greatest common divisor and the least common multiple equals the product of the numbers."]},
    "frac_ops": {
        "objectives": ["Add and subtract fractions with different denominators.", "Multiply and divide fractions."],
        "mistakes": [["Adding tops and bottoms: 1/2 + 1/3 = 2/5.", "Use a common denominator: 3/6 + 2/6 = 5/6."]],
        "summary": "Common denominator to add; multiply straight across; to divide, multiply by the reciprocal.",
        "facts": ["Fractions must have a common denominator before they are added or subtracted.", "To multiply fractions, multiply the numerators and multiply the denominators.",
                  "Dividing by a fraction is the same as multiplying by its reciprocal."]},
    "percent": {
        "objectives": ["Find a percentage of an amount.", "Change between percentages, fractions and decimals."],
        "mistakes": [["Thinking 50% of 30 is 50.", "50% means half: 50% of 30 = 15."]],
        "summary": "Per cent means out of 100.",
        "facts": ["A percentage is a number expressed as a fraction of 100.", "Per cent means per hundred."]},
    "ratio": {
        "objectives": ["Write and simplify a ratio.", "Share an amount in a given ratio."],
        "mistakes": [["Dividing the total by one part of the ratio.", "Add the parts first: to share 20 in 2 : 3, one part is 20 ÷ 5 = 4."]],
        "summary": "Add the parts, find one part, then multiply.",
        "facts": ["A ratio compares two or more quantities.", "A proportion states that two ratios are equal."]},
    "powers": {
        "objectives": ["Work out squares, cubes and other powers.", "Find square roots."],
        "mistakes": [["Thinking 3² = 6.", "3² = 3 × 3 = 9."]],
        "summary": "A power is repeated multiplication; a square root undoes a square.",
        "facts": ["An exponent shows how many times a number is multiplied by itself.", "A square root of a number is a value that, multiplied by itself, gives the number."]},
    "expressions": {
        "objectives": ["Use letters for numbers.", "Simplify and evaluate expressions."],
        "mistakes": [["Reading 3x as 3 + x.", "3x means 3 × x."], ["Adding unlike terms: 2x + 3y = 5xy.", "Only like terms can be added: 2x + 3x = 5x."]],
        "summary": "A letter stands for a number; substitute to evaluate.",
        "facts": ["In algebra, a variable is a letter that represents a number.", "An algebraic expression contains numbers, variables and operations.",
                  "To evaluate an expression, replace each variable with its value."]},
    "linear_eq": {
        "objectives": ["Solve one- and two-step linear equations.", "Check a solution by substituting it back."],
        "mistakes": [["Doing an operation to one side only.", "Whatever you do to one side, do to the other."]],
        "summary": "Keep the balance: do the same to both sides.",
        "facts": ["A linear equation is an equation in which the highest power of the variable is one."]},
    "gradient": {
        "objectives": ["Plot points on a grid.", "Find the gradient of a straight line."],
        "mistakes": [["Dividing the change in x by the change in y.", "Gradient = change in y ÷ change in x (rise over run)."]],
        "summary": "Gradient is rise over run.",
        "facts": ["The slope of a line is the change in y divided by the change in x."]},
    "angles": {
        "objectives": ["Use angle facts on a line, around a point and in a triangle."],
        "mistakes": [["Using 360° for angles on a straight line.", "Angles on a straight line make 180°; around a point they make 360°."]],
        "summary": "Line 180°, point 360°, triangle 180°.",
        "facts": ["Angles on a straight line add up to 180 degrees.", "Angles around a point add up to 360 degrees.", "The angles of a triangle add up to 180 degrees."]},
    "pythagoras": {
        "objectives": ["Find a missing side of a right-angled triangle."],
        "mistakes": [["Using the theorem when the triangle has no right angle.", "Pythagoras' theorem only works for right-angled triangles."],
                     ["Adding the squares when finding a shorter side.", "For a shorter side, subtract: a² = c² − b²."]],
        "summary": "In a right-angled triangle, a² + b² = c².",
        "facts": ["In a right-angled triangle, the square of the hypotenuse is equal to the sum of the squares of the other two sides.",
                  "The hypotenuse is the longest side of a right-angled triangle."]},
    "circles": {
        "objectives": ["Find the circumference and area of a circle."],
        "mistakes": [["Using the diameter where the radius is needed.", "The radius is half the diameter."]],
        "summary": "C = 2πr and A = πr².",
        "facts": ["The area of a circle is pi multiplied by the square of the radius.", "The circumference is the distance around a circle.",
                  "Pi is the ratio of a circle's circumference to its diameter."]},
    "averages": {
        "objectives": ["Find the mean, median and mode.", "Choose a suitable average."],
        "mistakes": [["Finding the median without sorting the values.", "Put the values in order first."]],
        "summary": "Mean: share out. Median: middle. Mode: most common.",
        "facts": ["The mean is the sum of the values divided by the number of values.", "The median is the middle value when the data are in order.",
                  "The mode is the value that appears most often."]},
    "probability": {
        "objectives": ["Give probabilities from 0 to 1.", "Find the probability of equally likely outcomes."],
        "mistakes": [["Giving a probability greater than 1.", "Probabilities are between 0 (impossible) and 1 (certain)."]],
        "summary": "Probability = favourable outcomes ÷ all outcomes, when all are equally likely.",
        "facts": ["Probability is a number between 0 and 1.", "An impossible event has a probability of 0.", "A certain event has a probability of 1."]},
    "quadratics": {
        "objectives": ["Solve quadratic equations by factorising.", "Use the quadratic formula."],
        "mistakes": [["Dividing both sides by x and losing the solution x = 0.", "Factorise instead: x² = 3x gives x(x − 3) = 0, so x = 0 or x = 3."]],
        "summary": "Make it equal zero, then factorise or use the formula.",
        "facts": ["A quadratic equation is an equation in which the highest power of the variable is two.", "The quadratic formula gives the solutions of a quadratic equation."]},
    "simultaneous": {
        "objectives": ["Solve two linear equations together by elimination."],
        "mistakes": [["Finding only one unknown.", "Substitute back to find the second unknown, then check both equations."]],
        "summary": "Eliminate one unknown, solve, then substitute back.",
        "facts": ["Simultaneous equations are equations that are solved together.", "The elimination method removes one variable by adding or subtracting equations."]},
    "indices": {
        "objectives": ["Use the laws of indices to simplify powers."],
        "mistakes": [["Multiplying the indices when multiplying powers: x² × x³ = x⁶.", "Add the indices: x² × x³ = x⁵."]],
        "summary": "Multiply: add indices. Divide: subtract. Power of a power: multiply.",
        "facts": ["When powers with the same base are multiplied, the exponents are added.", "When powers with the same base are divided, the exponents are subtracted.",
                  "Any non-zero number raised to the power zero is equal to one."]},
    "trig": {
        "objectives": ["Use sine, cosine and tangent in right-angled triangles."],
        "mistakes": [["Labelling sides from the wrong angle.", "Opposite and adjacent depend on which angle you are using."]],
        "summary": "SOH CAH TOA.",
        "facts": ["The sine of an angle is the length of the opposite side divided by the length of the hypotenuse.",
                  "The cosine of an angle is the length of the adjacent side divided by the length of the hypotenuse.",
                  "The tangent of an angle is the length of the opposite side divided by the length of the adjacent side."]},
    "sequences": {
        "objectives": ["Find the common difference of an arithmetic sequence.", "Find any term of an arithmetic sequence."],
        "mistakes": [["Using n × d for the nth term.", "nth term = a + (n − 1)d."]],
        "summary": "Arithmetic sequences change by the same amount each time.",
        "facts": ["An arithmetic sequence is a sequence in which the difference between consecutive terms is constant.",
                  "The constant difference between terms of an arithmetic sequence is called the common difference."]},
    "functions": {
        "objectives": ["Use function notation.", "Combine functions."],
        "mistakes": [["Applying f first in f(g(x)).", "Work from the inside out: apply g first, then f."]],
        "summary": "A function gives one output for each input.",
        "facts": ["A function is a rule that assigns exactly one output to each input.", "The domain of a function is the set of its possible inputs."]},
    "differentiation": {
        "objectives": ["Differentiate powers of x.", "Find the gradient of a curve at a point."],
        "mistakes": [["Forgetting to lower the power: d/dx x³ = 3x³.", "Multiply by the power, then lower it by one: 3x²."]],
        "summary": "Bring the power down and reduce it by one.",
        "facts": ["The derivative of a function gives the rate of change of the function.", "The derivative at a point is the slope of the tangent line at that point."]},
    "integration": {
        "objectives": ["Integrate powers of x.", "Find areas with definite integrals."],
        "mistakes": [["Forgetting the constant of integration.", "An indefinite integral needs + C."]],
        "summary": "Raise the power by one and divide by the new power; add C.",
        "facts": ["Integration is the reverse process of differentiation.", "A definite integral gives the area under a curve between two limits."]},
    "logs": {
        "objectives": ["Change between powers and logarithms.", "Use the laws of logarithms."],
        "mistakes": [["Writing log(a + b) = log a + log b.", "The rule is log(ab) = log a + log b."]],
        "summary": "A logarithm asks: what power gives this number?",
        "facts": ["The logarithm of a number is the exponent to which the base must be raised to produce that number.", "The logarithm of a product is the sum of the logarithms."]},
    "spread": {
        "objectives": ["Find the range, variance and standard deviation."],
        "mistakes": [["Forgetting to square the differences.", "Variance uses squared differences from the mean."]],
        "summary": "Spread tells how far data are from the middle.",
        "facts": ["The range is the difference between the largest and smallest values.", "The standard deviation is the square root of the variance."]},
    "binomial": {
        "objectives": ["Recognise a binomial situation.", "Find binomial probabilities."],
        "mistakes": [["Leaving out the n choose k factor.", "Count the arrangements: multiply by n choose k."]],
        "summary": "Fixed trials, two outcomes, same chance each time.",
        "facts": ["The binomial distribution gives the number of successes in a fixed number of independent trials.",
                  "In a binomial distribution, each trial has only two possible outcomes."]},
    "combinatorics": {
        "objectives": ["Count arrangements with factorials.", "Count selections with combinations."],
        "mistakes": [["Using permutations when order does not matter.", "If order does not matter, use combinations."]],
        "summary": "Order matters: permutations. Order does not matter: combinations.",
        "facts": ["The factorial of n is the product of all positive whole numbers from 1 to n.",
                  "A combination is a selection of items in which order does not matter."]},
    "matrices": {
        "objectives": ["Find the determinant of a 2 by 2 matrix.", "Decide whether a matrix has an inverse."],
        "mistakes": [["Calculating ab − cd.", "The determinant of [[a, b], [c, d]] is ad − bc."]],
        "summary": "Determinant ad − bc; zero means no inverse.",
        "facts": ["A matrix is a rectangular array of numbers arranged in rows and columns.",
                  "A square matrix has an inverse if and only if its determinant is not zero."]},
    "vectors": {
        "objectives": ["Find the magnitude of a vector.", "Use the dot product to test for perpendicular vectors."],
        "mistakes": [["Adding the components to find the magnitude.", "Square, add, then take the square root."]],
        "summary": "Magnitude by Pythagoras; dot product zero means perpendicular.",
        "facts": ["A vector is a quantity that has both magnitude and direction.", "Two non-zero vectors are perpendicular if their dot product is zero."]},
    "complex": {
        "objectives": ["Calculate with complex numbers.", "Find the modulus of a complex number."],
        "mistakes": [["Writing i² = 1.", "i² = −1."]],
        "summary": "i² = −1, and the modulus of a + bi is √(a² + b²).",
        "facts": ["The imaginary unit i is defined so that i squared equals minus one.", "A complex number has a real part and an imaginary part."]},
    "limits": {
        "objectives": ["Find limits by substitution and by factorising."],
        "mistakes": [["Saying a limit does not exist because substitution gives 0/0.", "0/0 means try another method, such as factorising."]],
        "summary": "A limit is the value a function approaches.",
        "facts": ["A limit is the value that a function approaches as the input approaches some value."]},
    "series": {
        "objectives": ["Sum a finite geometric series.", "Decide when an infinite geometric series has a sum."],
        "mistakes": [["Using the infinite sum when the size of r is 1 or more.", "The infinite sum exists only when |r| < 1."]],
        "summary": "Each term is r times the last; the infinite sum needs |r| < 1.",
        "facts": ["A geometric series is a series in which each term is a constant multiple of the previous term.",
                  "An infinite geometric series converges when the absolute value of the common ratio is less than one."]},
    "regression": {
        "objectives": ["Find a least-squares line.", "Use it to make predictions."],
        "mistakes": [["Predicting far outside the data.", "Extrapolation can be unreliable."]],
        "summary": "The least-squares line makes the squared errors as small as possible.",
        "facts": ["The method of least squares chooses the line that minimises the sum of the squared residuals.",
                  "The least-squares regression line passes through the mean of x and the mean of y."]},
    "eigen": {
        "objectives": ["Find the eigenvalues of a 2 by 2 matrix."],
        "mistakes": [["Accepting the zero vector as an eigenvector.", "Eigenvectors must be non-zero."]],
        "summary": "Av = λv: the matrix only stretches v.",
        "facts": ["An eigenvector of a matrix is a non-zero vector that changes only by a scalar factor when the matrix is applied.",
                  "The scalar factor for an eigenvector is called an eigenvalue."]},
    "expectation": {
        "objectives": ["Find the expected value of a random variable."],
        "mistakes": [["Taking the plain average of the values.", "Weight each value by its probability."]],
        "summary": "Expected value is the probability-weighted average.",
        "facts": ["The expected value of a random variable is the sum of each value multiplied by its probability."]},
    "logic": {
        "objectives": ["Complete truth tables for AND, OR and IF…THEN."],
        "mistakes": [["Thinking 'if p then q' is false whenever p is false.", "It is false only when p is true and q is false."]],
        "summary": "AND needs both; OR needs at least one; IF…THEN fails only for true then false.",
        "facts": ["A conjunction is true only when both of its statements are true.", "A disjunction is true when at least one of its statements is true.",
                  "A truth table lists the truth value of a statement for every combination of inputs."]},
    "bayes": {
        "objectives": ["Use Bayes' theorem to update a probability."],
        "mistakes": [["Confusing P(A given B) with P(B given A).", "They are usually different; Bayes' theorem connects them."]],
        "summary": "Bayes' theorem turns P(B given A) into P(A given B).",
        "facts": ["Bayes' theorem describes the probability of an event based on prior knowledge of related conditions.",
                  "A conditional probability is the probability of an event given that another event has occurred."]},
    "taylor": {
        "objectives": ["Find Taylor coefficients.", "Use the series for e to the x."],
        "mistakes": [["Forgetting to divide by n factorial.", "The coefficient is the nth derivative at 0 divided by n!."]],
        "summary": "A Taylor series builds a function from its derivatives at one point.",
        "facts": ["A Taylor series represents a function as an infinite sum of terms calculated from its derivatives at a single point."]},
    "markov": {
        "objectives": ["Use a transition matrix.", "Find a stationary distribution for two states."],
        "mistakes": [["Using the whole history to predict the next state.", "In a Markov chain only the current state matters."]],
        "summary": "The next state depends only on the current state.",
        "facts": ["A Markov chain is a process in which the probability of each event depends only on the state reached in the previous event.",
                  "A stationary distribution of a Markov chain does not change over time."]},
    "char_roots": {
        "objectives": ["Solve second-order linear differential equations with constant coefficients."],
        "mistakes": [["Forgetting the second solution.", "With two different real roots, include both exponentials."]],
        "summary": "Try y = e^(rx) and solve the characteristic equation.",
        "facts": ["A linear differential equation with constant coefficients can be solved using its characteristic equation."]},
    "radius_conv": {
        "objectives": ["Find the radius of convergence with the ratio test."],
        "mistakes": [["Assuming convergence on the boundary.", "Test the endpoints separately."]],
        "summary": "Inside the radius it converges; outside it diverges.",
        "facts": ["The radius of convergence of a power series is the radius of the largest disk in which the series converges.",
                  "The ratio test can be used to find the radius of convergence of a power series."]},
}
