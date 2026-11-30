import { describe, expect, it } from "vitest";

import { textoTotal } from "./formatacao";

describe("textoTotal", () => {
  it("fala em singular e plural e separa os milhares", () => {
    expect(textoTotal(0)).toBe("Nenhum resultado");
    expect(textoTotal(1)).toBe("1 resultado");
    expect(textoTotal(2)).toBe("2 resultados");
    expect(textoTotal(2500)).toBe("2.500 resultados");
  });
});
