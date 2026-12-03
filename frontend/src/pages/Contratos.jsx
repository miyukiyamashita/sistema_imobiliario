import { useEffect, useState } from "react";
import { Field } from "../components/Layout";
import { apiRequest } from "../services/api";

const dinheiro = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const hojeISO = new Date().toISOString().split("T")[0];

const badgeStatus = {
  AGUARDANDO_ACEITE: { texto: "Aguardando Aceite", cor: "amber" },
  ASSINADO: { texto: "Assinado", cor: "green" },
  REVISAO_SOLICITADA: { texto: "Revisão Solicitada", cor: "red" },
  CANCELADO: { texto: "Cancelado", cor: "red" },
};

export default function Contratos({ token, perfil }) {
  const admin = perfil === "CORRETOR_ADMIN";
  const cliente = perfil === "CLIENTE";
  const [contratos, setContratos] = useState([]);
  const [propostasAceitas, setPropostasAceitas] = useState([]);
  const [carregando, setCarregando] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState("");
  const [sucesso, setSucesso] = useState("");

  const [propostaId, setPropostaId] = useState("");
  const [tipo, setTipo] = useState("VENDA");
  const [valorFinal, setValorFinal] = useState("");
  const [dataInicio, setDataInicio] = useState("");
  const [dataTermino, setDataTermino] = useState("");
  const [arquivoPdf, setArquivoPdf] = useState(null);

  const [revisaoId, setRevisaoId] = useState(null);
  const [observacao, setObservacao] = useState("");
  const [processandoId, setProcessandoId] = useState(null);

  async function carregarDados() {
    setCarregando(true);
    setErro("");
    try {
      const lista = await apiRequest("/contratos/", {}, token);
      setContratos(lista);
      if (admin) {
        const recebidas = await apiRequest("/propostas/recebidas", {}, token);
        const usadas = new Set(lista.filter((c) => c.status !== "CANCELADO").map((c) => c.proposta_id));
        const livres = recebidas.filter((p) => p.status === "ACEITA" && !usadas.has(p.id));
        setPropostasAceitas(livres);
        if (livres.length > 0 && !propostaId) aoSelecionarProposta(String(livres[0].id), livres);
      }
    } catch (e) {
      setErro(e.message);
    } finally {
      setCarregando(false);
    }
  }

  useEffect(() => {
    if (token && token !== "demo-token") carregarDados();
  }, [token]);

  function aoSelecionarProposta(id, lista = propostasAceitas) {
    setPropostaId(id);
    const p = lista.find((item) => String(item.id) === String(id));
    if (p) {
      const valor = p.contraproposta_valor ?? p.valor_proposto;
      if (valor) setValorFinal(String(valor));
      if (p.tipo_proposta) setTipo(p.tipo_proposta === "ALUGUEL" ? "LOCACAO" : "VENDA");
    }
  }

  async function registrarContrato(e) {
    e.preventDefault();
    setErro("");
    setSucesso("");
    if (!propostaId || !valorFinal || !dataInicio || !arquivoPdf) {
      setErro("Preencha todos os campos obrigatórios e anexe o PDF.");
      return;
    }
    const fd = new FormData();
    fd.append("proposta_id", propostaId);
    fd.append("tipo", tipo);
    fd.append("valor_final", valorFinal);
    fd.append("data_inicio", dataInicio);
    if (tipo === "LOCACAO" && dataTermino) fd.append("data_termino", dataTermino);
    fd.append("arquivo_pdf", arquivoPdf);

    setEnviando(true);
    try {
      await apiRequest("/contratos/", { method: "POST", body: fd }, token);
      setSucesso("Contrato enviado para aceite do cliente!");
      setPropostaId("");
      setValorFinal("");
      setDataInicio("");
      setDataTermino("");
      setArquivoPdf(null);
      e.target.reset();
      await carregarDados();
    } catch (err) {
      setErro(err.message);
    } finally {
      setEnviando(false);
    }
  }

  async function responderContrato(id, acao) {
    setErro("");
    setSucesso("");
    setProcessandoId(id);
    try {
      await apiRequest(
        `/contratos/${id}/responder`,
        { method: "PATCH", body: { acao, observacao: acao === "REVISAR" ? observacao : null } },
        token
      );
      setSucesso(acao === "ACEITAR" ? "Contrato assinado com sucesso!" : "Pedido de revisão enviado.");
      setRevisaoId(null);
      setObservacao("");
      await carregarDados();
    } catch (err) {
      setErro(err.message);
    } finally {
      setProcessandoId(null);
    }
  }

  async function cancelarContrato(id) {
    setErro("");
    setSucesso("");
    setProcessandoId(id);
    try {
      await apiRequest(`/contratos/${id}/cancelar`, { method: "PATCH" }, token);
      setSucesso("Contrato cancelado! O imóvel voltou a ficar disponível no catálogo.");
      setRevisaoId(null);
      await carregarDados();
    } catch (err) {
      setErro(err.message);
    } finally {
      setProcessandoId(null);
    }
  }

  async function reenviarPdf(id, arquivo) {
    if (!arquivo) return;
    setErro("");
    setSucesso("");
    setProcessandoId(id);
    const fd = new FormData();
    fd.append("arquivo_pdf", arquivo);
    try {
      await apiRequest(`/contratos/${id}/pdf`, { method: "PATCH", body: fd }, token);
      setSucesso("PDF revisado enviado novamente para aceite do cliente.");
      await carregarDados();
    } catch (err) {
      setErro(err.message);
    } finally {
      setProcessandoId(null);
    }
  }

  return (
    <div className="space-y-7">
      {erro && <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{erro}</div>}
      {sucesso && <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">{sucesso}</div>}

      {admin && (
        <form onSubmit={registrarContrato} className="rounded-2xl border border-slate-200 bg-white p-6 space-y-5">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Registrar Novo Contrato</h2>
            <p className="text-xs text-slate-500 mt-1">Anexe o PDF com os termos combinados para aceite do cliente.</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <Field label="Proposta Aceita *">
              <select className="input" value={propostaId} onChange={(e) => aoSelecionarProposta(e.target.value)} required>
                <option value="">{propostasAceitas.length ? "Selecione..." : "Nenhuma proposta aceita pendente"}</option>
                {propostasAceitas.map((p) => (
                  <option key={p.id} value={p.id}>
                    Proposta #{p.id} · Imóvel #{p.imovel_id} ({dinheiro.format(p.contraproposta_valor ?? p.valor_proposto)})
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Tipo de Contrato">
              <select className="input bg-slate-50" value={tipo} disabled>
                <option value="VENDA">Venda</option>
                <option value="LOCACAO">Locação</option>
              </select>
            </Field>
            <Field label="Valor Acordado (R$)">
              <input type="number" className="input bg-slate-50" value={valorFinal} readOnly />
            </Field>
            <Field label="Data de Início da Vigência *">
              <input
                type="date"
                className="input"
                min={hojeISO}
                max="2036-12-31"
                value={dataInicio}
                onChange={(e) => setDataInicio(e.target.value)}
                required
              />
            </Field>
            {tipo === "LOCACAO" && (
              <Field label="Data de Término da Vigência">
                <input
                  type="date"
                  className="input"
                  min={dataInicio || hojeISO}
                  max="2046-12-31"
                  value={dataTermino}
                  onChange={(e) => setDataTermino(e.target.value)}
                />
              </Field>
            )}
            <Field label="Minuta do Contrato (.PDF) *">
              <input
                type="file"
                accept="application/pdf,.pdf"
                className="input file:mr-3 file:rounded-lg file:border-0 file:bg-blue-50 file:px-3 file:py-1 file:text-xs file:font-semibold file:text-blue-700"
                onChange={(e) => setArquivoPdf(e.target.files?.[0] || null)}
                required
              />
            </Field>
          </div>
          <div className="flex justify-end">
            <button type="submit" disabled={enviando} className="btn-primary">
              {enviando ? "Enviando..." : "Enviar Contrato para Aceite"}
            </button>
          </div>
        </form>
      )}

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="border-b border-slate-100 px-6 py-5">
          <h3 className="font-bold text-slate-900">Contratos Registrados</h3>
          <p className="mt-1 text-xs text-slate-400">Baixe o PDF e acompanhe o status de aceite</p>
        </div>

        {carregando ? (
          <p className="p-6 text-sm text-slate-500">Carregando contratos...</p>
        ) : contratos.length === 0 ? (
          <p className="p-6 text-sm text-slate-500">Nenhum contrato registrado.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {contratos.map((c) => {
              const st = badgeStatus[c.status] || { texto: c.status, cor: "amber" };
              const podeCancelar = c.status !== "CANCELADO" && (admin || c.status !== "ASSINADO");
              return (
                <div key={c.id} className="p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-4">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2.5">
                        <span className="font-bold text-slate-900">Contrato #{c.id}</span>
                        <span className="text-xs text-slate-500">
                          Proposta #{c.proposta_id} · Imóvel #{c.imovel_id} · {c.tipo === "VENDA" ? "Venda" : "Locação"}
                        </span>
                        <span className={`status ${st.cor}`}><span />{st.texto}</span>
                      </div>
                      <p className="text-sm text-slate-600">
                        Valor final: <strong className="text-slate-900">{dinheiro.format(c.valor_final)}</strong> · Início em{" "}
                        {new Date(`${c.data_inicio}T12:00:00`).toLocaleDateString("pt-BR")}
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      <a
                        href={`${API_BASE}/contratos/${c.id}/pdf`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        Baixar PDF
                      </a>

                      {cliente && c.status === "AGUARDANDO_ACEITE" && (
                        <>
                          <button
                            type="button"
                            disabled={processandoId === c.id}
                            onClick={() => responderContrato(c.id, "ACEITAR")}
                            className="rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
                          >
                            Aceitar Contrato
                          </button>
                          <button
                            type="button"
                            disabled={processandoId === c.id}
                            onClick={() => { setRevisaoId(revisaoId === c.id ? null : c.id); setObservacao(""); }}
                            className="rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2 text-xs font-semibold text-amber-800 hover:bg-amber-100"
                          >
                            Solicitar Revisão
                          </button>
                        </>
                      )}

                      {admin && c.status === "REVISAO_SOLICITADA" && (
                        <label className="cursor-pointer rounded-xl bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-blue-700">
                          Enviar PDF Revisado
                          <input type="file" accept="application/pdf,.pdf" className="hidden" onChange={(e) => reenviarPdf(c.id, e.target.files?.[0])} />
                        </label>
                      )}

                      {podeCancelar && (
                        <button
                          type="button"
                          disabled={processandoId === c.id}
                          onClick={() => cancelarContrato(c.id)}
                          className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2 text-xs font-semibold text-red-700 hover:bg-red-100"
                        >
                          Cancelar Contrato
                        </button>
                      )}
                    </div>
                  </div>

                  {c.observacao_cliente && (
                    <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900">
                      <strong>Observação do cliente:</strong> {c.observacao_cliente}
                    </div>
                  )}

                  {cliente && revisaoId === c.id && (
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3">
                      <label className="block text-xs font-semibold text-slate-700">Descreva o ajuste desejado:</label>
                      <textarea rows={2} className="input bg-white" value={observacao} onChange={(e) => setObservacao(e.target.value)} />
                      <div className="flex justify-end gap-2">
                        <button type="button" onClick={() => setRevisaoId(null)} className="rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-600">
                          Cancelar
                        </button>
                        <button type="button" onClick={() => responderContrato(c.id, "REVISAR")} className="rounded-lg bg-amber-600 px-3.5 py-1.5 text-xs font-semibold text-white">
                          Enviar Revisão
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
