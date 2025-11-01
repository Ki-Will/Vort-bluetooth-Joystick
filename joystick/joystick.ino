#include <SoftwareSerial.h>
const int vrx = A3;
const int vry = A2;
const int button = 4;
SoftwareSerial bt(10,11);

void setup(){
  bt.begin(9600);
  pinMode(button, INPUT_PULLUP);
  }
void loop(){
  int xValue = analogRead(vrx);
  int yValue = analogRead(vry);
  int buttonState = digitalRead(button);
  buttonState = !buttonState;
  bt.print(xValue);
  bt.print(",");
  bt.print(yValue);
  bt.print(",");
  bt.println(buttonState);
  delay(100);
  }





