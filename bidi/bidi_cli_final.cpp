#include "pdfbidi_final.h"
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>
// stdin lines: "T <hex>"  -> prints type number;  "R|L <hex> <hex> ..." -> visual order as hex
int main() {
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    std::string mode; in >> mode;
    std::vector<int> cps; std::string h;
    while (in >> h) cps.push_back(std::stoul(h, nullptr, 16));
    if (mode == "T") { printf("%d\n", (int)pdfbidi::GetBidiType(cps[0])); continue; }
    std::vector<pdfbidi::BidiType> t;
    for (auto c : cps) t.push_back(pdfbidi::GetBidiType(c));
    auto order = pdfbidi::VisualOrder(t, mode == "R");
    for (size_t i = 0; i < order.size(); ++i) printf(i ? " %X" : "%X", (unsigned)cps[order[i]]);
    printf("\n");
  }
}
