\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{selfbook}[2025/02/25 v0.1 Book Template for Self Use]
\LoadClass[10pt, a4paper, oneside]{ctexbook}

% 定义默认信息
\author{乐绎华}
\def\studentid#1{\gdef\@studentid{#1}}
\studentid{23363017}
\date{\today}

\RequirePackage{amsmath}
\RequirePackage{mathtools}
\RequirePackage{amsthm}
\RequirePackage{amssymb}
\RequirePackage{bm}
\RequirePackage{graphicx}
\RequirePackage{fancyhdr}
\RequirePackage{mathrsfs}
\RequirePackage{float}
\RequirePackage{listings}
\RequirePackage{xcolor}
\RequirePackage[framemethod=TikZ]{mdframed}
\RequirePackage{enumitem}
\RequirePackage{tikz}
\RequirePackage{centernot}
\RequirePackage{gensymb}
\RequirePackage{hyperref}
\hypersetup{
    colorlinks=true,
    linkcolor=blue,
    filecolor=magenta,
    urlcolor=cyan,
    pdftitle={\@title},
    pdfauthor={\@author},
    pdfsubject={数学笔记}, % 设置PDF文档的主题为"数学笔记"
    pdfkeywords={数学}, % 设置PDF文档的关键词为"数学"
    bookmarksnumbered=true,
    bookmarksopen=true,
    bookmarksopenlevel=6, % 并没有展开6级
    pdfstartview=FitH,
    pdfpagemode=UseOutlines,
    pdfborder={0 0 0}
}
\RequirePackage{cleveref}

% 设置页眉页脚
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\@title}  % 页眉左侧显示标题
\fancyhead[C]{\leftmark}
\fancyhead[R]{\@author \quad \@studentid} % 页眉右侧显示作者和学号
\fancyfoot[C]{\thepage}   % 页脚居中显示页码

% 设置标题页
\renewcommand{\maketitle}{
    \begin{center}
        {\Huge\bfseries \@title \par}
        \vspace{0.3cm}
        {\large\@author \par}
        {学号：\@studentid \par}
        {\@date \par}
        \vspace{0.5cm}
    \end{center}
}


% 设置listings样式
\lstset{
    basicstyle=\ttfamily,
    numbers=left,
    numberstyle=\tiny,
    frame=single,
    breaklines=true
}

\linespread{1.5}
\newtheorem{theorem}{Théorème}
\newtheorem{definition}{Définition}
\newtheorem{lemma}{Lemme}
\newtheorem{corollary}{Corollaire}
\newtheorem{example}{Exemple}
\newtheorem{proposition}{Proposition}
\newtheorem{remark}{Remarque}
\newtheorem{exercise}{Exercice}
\newtheorem*{note}{Note}
\newtheorem{property}{Propriété}
\mdfdefinestyle{notestyle}{
    linecolor=gray,
    backgroundcolor=gray!10,
    linewidth=1pt,
    innertopmargin=10pt,
    innerbottommargin=10pt,
    leftmargin=0pt,
    rightmargin=0pt
}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 加载必要的包
\RequirePackage{tikz}
\RequirePackage{needspace}
% 定义证明环境
% [begin]define a new environment for proof
\newenvironment{prf}[1][]{%
    % 框架样式设置
    \ifstrempty{#1}
    % 无标题情况
    {
        \mdfsetup{%
        frametitle={%
        \tikz[baseline=(current bounding box.east),outer sep=0pt]
        \node[anchor=east,rectangle,fill=red!20]
        {\strut Preuve~};}}
    }% 有标题情况
    {
        \mdfsetup{%
        frametitle={%
        \tikz[baseline=(current bounding box.east),outer sep=0pt]
        \node[anchor=east,rectangle,fill=red!20]
        {\strut Preuve~:~#1};}}%
    }%
    % 两种情况共有的设置
    \mdfsetup{
        innertopmargin=10pt,linecolor=red!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }

    % 开始带框架的环境
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\qed\end{mdframed}}% 结束环境并添加证明完毕符号
\crefname{prf}{Preuve}{Preuves}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义解答环境
% [begin]define a new environment for proof
\newenvironment{soln}[1][]{%
    % 框架样式设置
    \ifstrempty{#1}
    % 无标题情况
    {
        \mdfsetup{%
        frametitle={%
        \tikz[baseline=(current bounding box.east),outer sep=0pt]
        \node[anchor=east,rectangle,fill=red!20]
        {\strut Solution~};}}
    }% 有标题情况
    {
        \mdfsetup{%
        frametitle={%
        \tikz[baseline=(current bounding box.east),outer sep=0pt]
        \node[anchor=east,rectangle,fill=red!20]
        {\strut Solution~:~#1};}}%
    }%
    % 两种情况共有的设置
    \mdfsetup{
        innertopmargin=10pt,linecolor=red!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }

    % 开始带框架的环境
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\qed\end{mdframed}}% 结束环境并添加证明完毕符号
\crefname{soln}{Solution}{Solutions}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义练习环境
% [begin]define a new environment for exercise
\newcounter{exr}[chapter] \setcounter{exr}{0}
\renewcommand{\theexr}{\arabic{exr}}
\newenvironment{exr}{%
    \refstepcounter{exr}% 计数器递增
    \mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=blue!20]
    {\strut Exercice~\theexr};}}%
    % 设置环境样式
    \mdfsetup{
        innertopmargin=10pt,linecolor=blue!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    % 开始带框架的环境
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}% 结束环境
\crefname{exr}{Exercice}{Exercices}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义定理环境
\newcounter{thm}[chapter] \setcounter{thm}{0}
\renewcommand{\thethm}{\arabic{thm}}
\newenvironment{thm}[1][]{%
    \refstepcounter{thm}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=cyan!20]
    {\strut Théorème~\thethm};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=cyan!20]
    {\strut Théorème~\thethm:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=cyan!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{thm}{Théorème}{Théorèmes}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义性质环境
\newcounter{ppt}[chapter] \setcounter{ppt}{0}
\renewcommand{\theppt}{\arabic{ppt}}
\newenvironment{ppt}[1][]{%
    \refstepcounter{ppt}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=magenta!20]
    {\strut Propriété~\theppt};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=magenta!20]
    {\strut Propriété~\theppt:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=magenta!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{ppt}{Propriété}{Propriétés}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义引理环境
\newcounter{lem}[chapter] \setcounter{lem}{0}
\renewcommand{\thelem}{\arabic{lem}}
\newenvironment{lem}[1][]{%
    \refstepcounter{lem}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=purple!20]
    {\strut Lemme~\thelem};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=purple!20]
    {\strut Lemme~\thelem:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=purple!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{lem}{Lemme}{Lemmes}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义命题环境
\newcounter{prop}[chapter] \setcounter{prop}{0}
\renewcommand{\theprop}{\arabic{prop}}
\newenvironment{prop}[1][]{%
    \refstepcounter{prop}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=orange!20]
    {\strut Proposition~\theprop};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=orange!20]
    {\strut Proposition~\theprop:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=orange!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{prop}{Proposition}{Propositions}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义推论环境
\newcounter{cor}[chapter] \setcounter{cor}{0}
\renewcommand{\thecor}{\arabic{cor}}
\newenvironment{cor}[1][]{%
    \refstepcounter{cor}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=teal!20]
    {\strut Corollaire~\thecor};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=teal!20]
    {\strut Corollaire~\thecor:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=teal!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{cor}{Corollaire}{Corollaires}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义定义环境
\newcounter{defi}[chapter] \setcounter{defi}{0}
\renewcommand{\thedefi}{\arabic{defi}}
\newenvironment{defi}[1][]{%
    \refstepcounter{defi}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=green!20]
    {\strut Définition~\thedefi};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=green!20]
    {\strut Définition~\thedefi:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=green!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{defi}{Définition}{Définitions}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义rmk环境
\newcounter{rmk}[chapter] \setcounter{rmk}{0}
\renewcommand{\thermk}{\arabic{rmk}}
\newenvironment{rmk}[1][]{%
    \refstepcounter{rmk}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=gray!20]
    {\strut Remarque~\thermk};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=gray!20]
    {\strut Remarque~\thermk:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=gray!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{rmk}{Remarque}{Remarques}
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 定义例子环境
\newcounter{expl}[chapter] \setcounter{expl}{0}
\renewcommand{\theexpl}{\arabic{expl}}
\newenvironment{expl}[1][]{%
    \refstepcounter{expl}% 计数器递增
    \ifstrempty{#1}% 无标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=yellow!20]
    {\strut Exemple~\theexpl};}}
    }% 有标题情况
    {\mdfsetup{%
    frametitle={%
    \tikz[baseline=(current bounding box.east),outer sep=0pt]
    \node[anchor=east,rectangle,fill=yellow!20]
    {\strut Exemple~\theexpl:~#1};}}
    }%
    \mdfsetup{
        innertopmargin=10pt,linecolor=yellow!20,%
        linewidth=2pt,topline=true,%
        frametitleaboveskip=\dimexpr-\ht\strutbox\relax,%
        skipabove=\smallskipamount,
        skipbelow=\smallskipamount
    }
    \needspace{5\baselineskip} % 请求 5 行空间
    \begin{mdframed}[]\relax%
}
{\end{mdframed}}
\crefname{expl}{Exemple}{Exemples}




\renewenvironment{proof}{\begin{prf}}{\end{prf}}
\newenvironment{solution}{\begin{soln}}{\end{soln}}
\renewenvironment{exercise}{\begin{exr}}{\end{exr}}
\renewenvironment{definition}{\begin{defi}}{\end{defi}}
\renewenvironment{corollary}{\begin{cor}}{\end{cor}}
\renewenvironment{theorem}{\begin{thm}}{\end{thm}}
\renewenvironment{lemma}{\begin{lem}}{\end{lem}}
\renewenvironment{proposition}{\begin{prop}}{\end{prop}}
\renewenvironment{property}{\begin{ppt}}{\end{ppt}}



\def\Xint#1{\mathchoice
{\XXint\displaystyle\textstyle{#1}}%
{\XXint\textstyle\scriptstyle{#1}}%
{\XXint\scriptstyle\scriptscriptstyle{#1}}%
{\XXint\scriptscriptstyle\scriptscriptstyle{#1}}%
\!\int}
\def\XXint#1#2#3{{\setbox0=\hbox{$#1{#2#3}{\int}$ }
\vcenter{\hbox{$#2#3$ }}\kern-.6\wd0}}
\def\ddashint{\Xint=}
\def\dashint{\Xint-}





